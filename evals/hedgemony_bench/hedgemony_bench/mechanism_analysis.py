"""Prospectively frozen analysis for the reasoning-budget mechanism study."""

from __future__ import annotations

from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
from itertools import product
import json
import math
import random
from statistics import fmean
from typing import Any, Hashable

from .scoring import (
    component_scores,
    completion_text,
    decode_answer,
    forecasts_are_valid,
    has_required_shape,
    is_legal,
    overall_reward,
    parse_submission,
    portfolio_is_admissible,
)


TASK_MODES = ("full", "strategy_only", "transcription_control")
EFFORTS = ("low", "high")
OUTPUT_BUDGETS = (1_000, 2_000, 4_000, 8_000)
CORE_METRICS = (
    "reward",
    "calibration_score",
    "policy_score",
    "hedge_score",
    "consistency_score",
    "format_score",
    "legality_score",
    "answer_coverage",
)
TELEMETRY_FIELDS = (
    "request_started_at_utc",
    "latency_ms",
    "http_status",
    "request_id",
    "response_id",
    "response_model",
    "system_fingerprint",
    "service_tier",
    "finish_reason",
    "usage",
    "error",
    "raw_response_sha256",
)
USAGE_FIELDS = (
    "input_tokens",
    "output_tokens",
    "total_tokens",
    "reasoning_tokens",
    "cached_input_tokens",
    "accepted_prediction_tokens",
    "rejected_prediction_tokens",
)
BOOTSTRAP_SAMPLES = 10_000
BOOTSTRAP_SEED = 20260823


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def content_sha256(value: Any) -> str:
    encoded = value if isinstance(value, bytes) else canonical_json(value).encode()
    return sha256(encoded).hexdigest()


def _info(row: dict[str, Any]) -> dict[str, Any]:
    value = row.get("info", {})
    return json.loads(value) if isinstance(value, str) else value


def answer_coverage(row: dict[str, Any]) -> bool:
    return not bool(row.get("error")) and bool(
        completion_text(row.get("completion")).strip()
    )


def validate_telemetry(row: dict[str, Any]) -> None:
    telemetry = row.get("telemetry")
    if not isinstance(telemetry, dict) or any(
        field not in telemetry for field in TELEMETRY_FIELDS
    ):
        raise AssertionError("row lacks the frozen telemetry envelope")
    usage = telemetry["usage"]
    if not isinstance(usage, dict) or any(field not in usage for field in USAGE_FIELDS):
        raise AssertionError("row lacks the frozen usage envelope")
    if not isinstance(telemetry["latency_ms"], (int, float)) or telemetry[
        "latency_ms"
    ] < 0:
        raise AssertionError("invalid request latency")
    digest = telemetry["raw_response_sha256"]
    if not isinstance(digest, str) or len(digest) != 64:
        raise AssertionError("invalid raw response digest")


def recompute_row(row: dict[str, Any]) -> dict[str, Any]:
    """Independently score a raw row and reject any stored mismatch."""
    validate_telemetry(row)
    if "answer" not in row:
        raise AssertionError("mechanism row has no answer key")
    scored = deepcopy(row)
    components = component_scores(row.get("completion"), row["answer"])
    rebuilt = {
        "reward": float(overall_reward(row.get("completion"), row["answer"])),
        **{f"{name}_score": float(value) for name, value in components.items()},
        "answer_coverage": float(answer_coverage(row)),
    }
    for metric, value in rebuilt.items():
        stored = row.get(metric, row.get("metrics", {}).get(metric))
        if stored is not None and not math.isclose(
            float(stored), value, rel_tol=0, abs_tol=1e-12
        ):
            raise AssertionError(
                f"stored {metric}={stored!r}, independently rebuilt {value!r}"
            )
        scored[metric] = value
    scored["failure_category"] = failure_category(scored)
    return scored


def failure_category(row: dict[str, Any]) -> str:
    """Assign one mutually exclusive operational/strategic failure category."""
    telemetry = row["telemetry"]
    if row.get("error") or telemetry.get("error"):
        return "provider_or_transport_error"
    text = completion_text(row.get("completion")).strip()
    output_tokens = telemetry["usage"].get("output_tokens")
    budget = int(_info(row)["maximum_output_tokens"])
    if not text and (
        telemetry.get("finish_reason") == "length"
        or (isinstance(output_tokens, (int, float)) and output_tokens >= budget)
    ):
        return "output_limit_without_final_answer"
    if not text:
        return "empty_success_response"
    submission = parse_submission(row.get("completion"))
    if submission is None:
        return "non_json_response"
    scenario = decode_answer(row["answer"])
    if not has_required_shape(submission):
        return "schema_invalid"
    if not forecasts_are_valid(submission, scenario):
        return "forecast_invalid"
    if not portfolio_is_admissible(submission, scenario):
        return "portfolio_inadmissible"
    if not is_legal(submission, scenario):
        return "reserve_mismatch"
    if component_scores(row.get("completion"), scenario)["policy"] < 1 - 1e-12:
        return "legal_but_strategically_suboptimal"
    return "oracle_legal_success"


def validate_complete_grid(rows: list[dict[str, Any]], rollouts: int = 3) -> None:
    counts: Counter[tuple[str, str, str, int]] = Counter()
    cells: set[str] = set()
    episodes: set[str] = set()
    for row in rows:
        info = _info(row)
        key = (
            str(info["task_mode"]),
            str(info["reasoning_effort"]),
            str(info["maximum_output_tokens"]),
            str(info["episode_id"]),
        )
        counts[key] += 1
        cells.add(str(info["pair_id"]))
        episodes.add(str(info["episode_id"]))
    expected_arms = set(product(TASK_MODES, EFFORTS, map(str, OUTPUT_BUDGETS)))
    observed_arms = {(mode, effort, budget) for mode, effort, budget, _ in counts}
    if observed_arms != expected_arms:
        raise AssertionError("mechanism rows do not contain the exact 24 arms")
    if len(cells) != 12 or len(episodes) != 24:
        raise AssertionError("mechanism rows require 12 cells and 24 renderings")
    if set(counts.values()) != {rollouts} or len(rows) != 1_728:
        raise AssertionError("mechanism rows do not contain three exact repeats")


def _metric(row: dict[str, Any], name: str) -> float:
    return float(row[name])


def _hierarchy(
    rows_by_arm: dict[Hashable, list[dict[str, Any]]], metric: str
) -> dict[str, dict[str, dict[Hashable, list[float]]]]:
    hierarchy: dict[str, dict[str, dict[Hashable, list[float]]]] = {}
    for arm, rows in rows_by_arm.items():
        for row in rows:
            info = _info(row)
            cell = str(info["pair_id"])
            rendering = str(info["episode_id"])
            hierarchy.setdefault(cell, {}).setdefault(rendering, {}).setdefault(
                arm, []
            ).append(_metric(row, metric))
    return hierarchy


def paired_contrast(
    rows_by_arm: dict[Hashable, list[dict[str, Any]]],
    weights: dict[Hashable, float],
    metric: str,
    *,
    seed: int,
    samples: int = BOOTSTRAP_SAMPLES,
) -> dict[str, Any]:
    """Paired cell/rendering/rollout bootstrap plus exact cell sign-flip test."""
    if set(rows_by_arm) != set(weights):
        raise AssertionError("contrast weights must name every supplied arm")
    hierarchy = _hierarchy(rows_by_arm, metric)
    cells = sorted(hierarchy)
    expected_renderings = 2
    for cell in cells:
        if len(hierarchy[cell]) != expected_renderings:
            raise AssertionError("contrast requires both paired neutral renderings")
        for rendering in hierarchy[cell].values():
            if set(rendering) != set(weights):
                raise AssertionError("contrast arm missing from paired rendering")

    def cell_effect(cell: str) -> float:
        arm_means = {
            arm: fmean(
                fmean(hierarchy[cell][rendering][arm])
                for rendering in sorted(hierarchy[cell])
            )
            for arm in weights
        }
        return sum(weights[arm] * arm_means[arm] for arm in weights)

    cell_effects = [cell_effect(cell) for cell in cells]
    estimate = fmean(cell_effects)
    rng = random.Random(seed)
    draws = []
    for _ in range(samples):
        sampled_cells = [rng.choice(cells) for _ in cells]
        values = []
        for cell in sampled_cells:
            renderings = sorted(hierarchy[cell])
            sampled_renderings = [rng.choice(renderings) for _ in renderings]
            arm_means = {}
            for arm in weights:
                arm_means[arm] = fmean(
                    rng.choice(hierarchy[cell][rendering][arm])
                    for rendering in sampled_renderings
                )
            values.append(sum(weights[arm] * arm_means[arm] for arm in weights))
        draws.append(fmean(values))
    ordered = sorted(draws)

    sign_flip = [
        abs(fmean(sign * value for sign, value in zip(signs, cell_effects)))
        for signs in product((-1.0, 1.0), repeat=len(cell_effects))
    ]
    p_value = sum(value >= abs(estimate) - 1e-15 for value in sign_flip) / len(
        sign_flip
    )
    return {
        "metric": metric,
        "estimate": estimate,
        "ci95": [
            ordered[int(0.025 * samples)],
            ordered[min(samples - 1, int(0.975 * samples))],
        ],
        "exact_cell_sign_flip_p": p_value,
        "weights": {str(key): value for key, value in weights.items()},
        "n_cells": len(cells),
        "bootstrap_samples": samples,
        "bootstrap_seed": seed,
        "randomization_draws": len(sign_flip),
    }


def holm_adjust(p_values: dict[str, float]) -> dict[str, float]:
    ordered = sorted(p_values, key=p_values.get)
    adjusted: dict[str, float] = {}
    running = 0.0
    count = len(ordered)
    for rank, name in enumerate(ordered):
        value = min(1.0, (count - rank) * p_values[name])
        running = max(running, value)
        adjusted[name] = running
    return adjusted


def arm_report(rows: list[dict[str, Any]]) -> dict[str, Any]:
    answered = [row for row in rows if row["answer_coverage"]]
    telemetry = [row["telemetry"] for row in rows]
    return {
        "attempts": len(rows),
        "means": {metric: fmean(_metric(row, metric) for row in rows) for metric in CORE_METRICS},
        "answered_only": {
            "selection_conditioned": True,
            "attempts": len(answered),
            "reward": fmean(row["reward"] for row in answered) if answered else None,
            "policy_score": fmean(row["policy_score"] for row in answered) if answered else None,
            "legality_score": fmean(row["legality_score"] for row in answered) if answered else None,
        },
        "failure_categories": dict(sorted(Counter(row["failure_category"] for row in rows).items())),
        "telemetry": {
            "mean_latency_ms": fmean(float(item["latency_ms"]) for item in telemetry),
            "availability": {
                field: sum(item[field] is not None for item in telemetry)
                for field in TELEMETRY_FIELDS
                if field not in {"latency_ms", "usage", "error"}
            },
            "usage_availability": {
                field: sum(item["usage"][field] is not None for item in telemetry)
                for field in USAGE_FIELDS
            },
            "mean_usage_when_available": {
                field: (
                    fmean(
                        float(item["usage"][field])
                        for item in telemetry
                        if item["usage"][field] is not None
                    )
                    if any(item["usage"][field] is not None for item in telemetry)
                    else None
                )
                for field in USAGE_FIELDS
            },
        },
    }


def mechanism_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    verified = [recompute_row(row) for row in rows]
    validate_complete_grid(verified)
    arms: dict[tuple[str, str, int], list[dict[str, Any]]] = defaultdict(list)
    for row in verified:
        info = _info(row)
        arms[(info["task_mode"], info["reasoning_effort"], int(info["maximum_output_tokens"]))].append(row)

    coverage_arms = {
        (effort, budget): arms[("full", effort, budget)]
        for effort in EFFORTS
        for budget in (1_000, 8_000)
    }
    coverage_weights = {
        ("high", 8_000): 1.0,
        ("low", 8_000): -1.0,
        ("high", 1_000): -1.0,
        ("low", 1_000): 1.0,
    }
    strategy_arms = {
        (mode, effort): arms[(mode, effort, 8_000)]
        for mode in ("strategy_only", "transcription_control")
        for effort in EFFORTS
    }
    strategy_weights = {
        ("strategy_only", "low"): 0.5,
        ("strategy_only", "high"): 0.5,
        ("transcription_control", "low"): -0.5,
        ("transcription_control", "high"): -0.5,
    }
    belief_arms = {
        (mode, effort): arms[(mode, effort, 8_000)]
        for mode in ("full", "strategy_only")
        for effort in EFFORTS
    }
    belief_weights = {
        ("full", "low"): 0.5,
        ("full", "high"): 0.5,
        ("strategy_only", "low"): -0.5,
        ("strategy_only", "high"): -0.5,
    }
    co_primary = {
        "full_coverage_reasoning_by_budget_interaction": paired_contrast(
            coverage_arms,
            coverage_weights,
            "answer_coverage",
            seed=BOOTSTRAP_SEED,
        ),
        "strategy_minus_transcription_policy_at_8000": paired_contrast(
            strategy_arms,
            strategy_weights,
            "policy_score",
            seed=BOOTSTRAP_SEED + 1,
        ),
    }
    adjusted = holm_adjust(
        {name: value["exact_cell_sign_flip_p"] for name, value in co_primary.items()}
    )
    for name, value in co_primary.items():
        value["holm_adjusted_p"] = adjusted[name]

    mechanism_decomposition = {
        "belief_formation_full_minus_supplied_beliefs_calibration_at_8000": paired_contrast(
            belief_arms,
            belief_weights,
            "calibration_score",
            seed=BOOTSTRAP_SEED + 2,
        ),
        "strategic_optimization_strategy_minus_transcription_policy_at_8000": co_primary[
            "strategy_minus_transcription_policy_at_8000"
        ],
    }

    control_8k = [
        row
        for effort in EFFORTS
        for row in arms[("transcription_control", effort, 8_000)]
    ]
    return {
        "schema_version": "hedgemony-reasoning-mechanism-summary-v1",
        "included_attempts": len(verified),
        "arms": {
            f"{mode}|{effort}|{budget}": arm_report(arm_rows)
            for (mode, effort, budget), arm_rows in sorted(arms.items())
        },
        "co_primary": co_primary,
        "mechanism_decomposition": mechanism_decomposition,
        "interface_control_gate": {
            "threshold": 0.95,
            "answer_coverage": fmean(row["answer_coverage"] for row in control_8k),
            "exact_legality": fmean(row["legality_score"] for row in control_8k),
            "passed": (
                fmean(row["answer_coverage"] for row in control_8k) >= 0.95
                and fmean(row["legality_score"] for row in control_8k) >= 0.95
            ),
        },
        "interpretation_boundary": (
            "The interface-control gate must pass before the strategy-minus-control "
            "contrast is interpreted as strategy-specific. Answered-only fields are "
            "selection-conditioned. This is one endpoint, not a causal claim about "
            "hidden reasoning or general strategic competence."
        ),
    }
