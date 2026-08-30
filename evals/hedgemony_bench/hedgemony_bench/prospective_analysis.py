"""Prospectively frozen validation and analysis for the two uncollected studies."""

from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import random
from statistics import fmean
from typing import Any, Hashable

from .analysis import CORE_METRICS, hierarchical_interval
from .scoring import (
    calibration_score,
    completion_text,
    consistency_score,
    format_score,
    hedge_score,
    legality_score,
    overall_reward,
    policy_score,
)


LABEL_VARIANTS = ("named", "anonymized")
FRAME_VARIANTS = ("neutral", "salience_trap")
BOOTSTRAP_SAMPLES = 10_000
BOOTSTRAP_SEED = 20260823
SCORERS = {
    "reward": overall_reward,
    "format_score": format_score,
    "legality_score": legality_score,
    "calibration_score": calibration_score,
    "policy_score": policy_score,
    "hedge_score": hedge_score,
    "consistency_score": consistency_score,
}


def _sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _read_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _info(row: dict[str, Any]) -> dict[str, Any]:
    value = row.get("info", {})
    return json.loads(value) if isinstance(value, str) else value


def _metric(row: dict[str, Any], name: str) -> float:
    if name == "answer_coverage":
        return float(answer_coverage(row))
    if name in row:
        return float(row[name])
    return float(row.get("metrics", {}).get(name, 0.0))


def answer_coverage(row: dict[str, Any]) -> bool:
    """Whether the provider returned any final-answer content for the attempt."""
    return not bool(row.get("error")) and bool(completion_text(row.get("completion")).strip())


def recompute_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Independently score every row and reject any stored score mismatch."""
    verified = []
    for index, row in enumerate(rows):
        if "answer" not in row:
            raise AssertionError(f"row {index} has no answer key")
        scored = deepcopy(row)
        for metric, scorer in SCORERS.items():
            value = float(scorer(row.get("completion"), row["answer"]))
            stored = row.get(metric, row.get("metrics", {}).get(metric))
            if stored is not None and abs(float(stored) - value) > 1e-12:
                raise AssertionError(
                    f"row {index} stored {metric}={stored!r}, recomputed {value!r}"
                )
            scored[metric] = value
        scored["answer_coverage"] = float(answer_coverage(row))
        verified.append(scored)
    return verified


def validate_balanced_grid(
    rows: list[dict[str, Any]],
    *,
    rollouts: int,
    protocol: str,
    prompt_condition: str,
) -> dict[str, int]:
    """Require exactly 12 cells × four renderings × the frozen rollout count."""
    counts: dict[tuple[str, str, str], int] = defaultdict(int)
    protocols = set()
    for row in rows:
        info = _info(row)
        if info.get("prompt_condition") != prompt_condition:
            raise AssertionError("prompt condition mismatch")
        key = (
            str(info.get("pair_id")),
            str(info.get("label_variant")),
            str(info.get("frame_variant")),
        )
        counts[key] += 1
        protocols.add(str(info.get("protocol_version")))
    cells = {key[0] for key in counts}
    expected = {
        (cell, label, frame)
        for cell in cells
        for label in LABEL_VARIANTS
        for frame in FRAME_VARIANTS
    }
    if len(cells) != 12 or set(counts) != expected:
        raise AssertionError("rows do not contain the exact 12-cell rendering grid")
    if set(counts.values()) != {rollouts}:
        raise AssertionError("unexpected rollout count within a rendering")
    if protocols != {protocol}:
        raise AssertionError(f"unexpected protocol versions: {protocols}")
    return {"cells": len(cells), "renderings": len(counts), "rows": len(rows)}


def _hierarchy(
    rows_by_arm: dict[Hashable, list[dict[str, Any]]], metric: str
) -> dict[str, dict[str, dict[Hashable, list[float]]]]:
    hierarchy: dict[str, dict[str, dict[Hashable, list[float]]]] = {}
    for arm, rows in rows_by_arm.items():
        for row in rows:
            info = _info(row)
            cell = str(info["pair_id"])
            rendering = f"{info['label_variant']}|{info['frame_variant']}"
            hierarchy.setdefault(cell, {}).setdefault(rendering, {}).setdefault(
                arm, []
            ).append(_metric(row, metric))
    return hierarchy


def paired_hierarchical_contrast(
    rows_by_arm: dict[Hashable, list[dict[str, Any]]],
    weights: dict[Hashable, float],
    metric: str,
    *,
    samples: int = BOOTSTRAP_SAMPLES,
    seed: int = BOOTSTRAP_SEED,
) -> dict[str, Any]:
    """Estimate an arm contrast while preserving cell/rendering pairing."""
    if set(rows_by_arm) != set(weights):
        raise AssertionError("contrast weights must name every and only included arm")
    hierarchy = _hierarchy(rows_by_arm, metric)
    cells = sorted(hierarchy)
    if not cells:
        raise AssertionError("no rows supplied")
    expected_renderings = {
        f"{label}|{frame}" for label in LABEL_VARIANTS for frame in FRAME_VARIANTS
    }
    for cell in cells:
        if set(hierarchy[cell]) != expected_renderings:
            raise AssertionError("contrast requires all four paired renderings")
        for rendering in expected_renderings:
            if set(hierarchy[cell][rendering]) != set(weights):
                raise AssertionError("contrast arm missing from a paired rendering")

    def arm_means(sampled: bool, rng: random.Random | None = None) -> dict[Hashable, float]:
        chosen_cells = (
            [rng.choice(cells) for _ in cells] if sampled and rng else cells
        )
        totals: dict[Hashable, list[float]] = {arm: [] for arm in weights}
        for cell in chosen_cells:
            rendering_names = sorted(hierarchy[cell])
            chosen_renderings = (
                [rng.choice(rendering_names) for _ in rendering_names]
                if sampled and rng
                else rendering_names
            )
            for arm in weights:
                rendering_values = []
                for rendering in chosen_renderings:
                    values = hierarchy[cell][rendering][arm]
                    rendering_values.append(
                        rng.choice(values) if sampled and rng else fmean(values)
                    )
                totals[arm].append(fmean(rendering_values))
        return {arm: fmean(values) for arm, values in totals.items()}

    direct_means = arm_means(False)
    direct = sum(weights[arm] * direct_means[arm] for arm in weights)
    rng = random.Random(seed)
    draws = []
    for _ in range(samples):
        means = arm_means(True, rng)
        draws.append(sum(weights[arm] * means[arm] for arm in weights))
    ordered = sorted(draws)
    return {
        "metric": metric,
        "estimate": direct,
        "ci95": [
            ordered[int(0.025 * samples)],
            ordered[min(samples - 1, int(0.975 * samples))],
        ],
        "weights": {str(arm): weight for arm, weight in weights.items()},
        "n_cells": len(cells),
        "bootstrap_samples": samples,
        "bootstrap_seed": seed,
        "bootstrap_unit": "cells, paired renderings within cells, and rollouts within arm-rendering",
    }


def _arm_report(rows: list[dict[str, Any]], seed_offset: int = 0) -> dict[str, Any]:
    means = {metric: fmean(_metric(row, metric) for row in rows) for metric in CORE_METRICS}
    means["answer_coverage"] = fmean(float(answer_coverage(row)) for row in rows)
    answered = [row for row in rows if answer_coverage(row)]
    return {
        "attempts": len(rows),
        "means": means,
        "hierarchical_intervals": {
            metric: hierarchical_interval(rows, metric, seed=BOOTSTRAP_SEED + seed_offset + index)
            for index, metric in enumerate(CORE_METRICS)
        },
        "answered_only_reward": {
            "selection_conditioned": True,
            "attempts": len(answered),
            "mean": fmean(_metric(row, "reward") for row in answered) if answered else None,
        },
    }


def reasoning_budget_summary(
    rows_by_arm: dict[tuple[str, int], list[dict[str, Any]]]
) -> dict[str, Any]:
    expected = {(effort, budget) for effort in ("low", "high") for budget in (1000, 2000, 4000, 8000)}
    if set(rows_by_arm) != expected:
        raise AssertionError("reasoning-budget summary requires all eight frozen arms")
    for rows in rows_by_arm.values():
        validate_balanced_grid(
            rows,
            rollouts=5,
            protocol="construct-challenge-v1-static-adversaries",
            prompt_condition="cued",
        )
    interaction_arms = {
        arm: rows_by_arm[arm]
        for arm in (("high", 8000), ("low", 8000), ("high", 1000), ("low", 1000))
    }
    weights = {
        ("high", 8000): 1.0,
        ("low", 8000): -1.0,
        ("high", 1000): -1.0,
        ("low", 1000): 1.0,
    }
    return {
        "schema_version": "hedgemony-reasoning-budget-summary-v1",
        "included_attempts": sum(len(rows) for rows in rows_by_arm.values()),
        "arms": {
            f"{effort}-{budget}": _arm_report(rows, index * 20)
            for index, ((effort, budget), rows) in enumerate(sorted(rows_by_arm.items()))
        },
        "co_primary_interactions": {
            "all_attempt_reward": paired_hierarchical_contrast(
                interaction_arms, weights, "reward", seed=BOOTSTRAP_SEED
            ),
            "final_answer_coverage": paired_hierarchical_contrast(
                interaction_arms,
                weights,
                "answer_coverage",
                seed=BOOTSTRAP_SEED + 1,
            ),
            "multiplicity": "Holm-adjusted p-values over these two tests; unadjusted 95% intervals shown",
        },
        "interpretation_boundary": "answered-only reward is selection-conditioned; all-attempt reward and coverage are co-primary",
    }


def construct_v2_summary(
    rows_by_condition: dict[tuple[str, str], list[dict[str, Any]]]
) -> dict[str, Any]:
    models = sorted({key[0] for key in rows_by_condition})
    if not models or set(rows_by_condition) != {
        (model, condition) for model in models for condition in ("cued", "uncued")
    }:
        raise AssertionError("construct-v2 summary requires both prompt arms per model")
    reports = []
    for model in models:
        arms = {
            condition: rows_by_condition[(model, condition)]
            for condition in ("cued", "uncued")
        }
        for condition, rows in arms.items():
            validate_balanced_grid(
                rows,
                rollouts=2,
                protocol="construct-challenge-v2-complementarity",
                prompt_condition=condition,
            )
        reports.append(
            {
                "model": model,
                "conditions": {
                    condition: _arm_report(rows, index * 20)
                    for index, (condition, rows) in enumerate(arms.items())
                },
                "uncued_minus_cued_reward": paired_hierarchical_contrast(
                    arms,
                    {"uncued": 1.0, "cued": -1.0},
                    "reward",
                    seed=BOOTSTRAP_SEED,
                ),
            }
        )
    return {
        "schema_version": "hedgemony-construct-v2-model-summary-v1",
        "included_attempts": sum(len(rows) for rows in rows_by_condition.values()),
        "models": reports,
        "interpretation_boundary": "model-wise validation of frozen v2 difficulty; not a developer-origin comparison",
    }


def registry_from_progress(
    package_root: Path,
    *,
    progress_path: Path,
    contract_path: Path,
) -> dict[str, Any]:
    """Bind every accepted prospective batch to its immutable raw artifacts."""
    contract = json.loads(contract_path.read_text())
    progress = json.loads(progress_path.read_text())
    if progress["contract_root_sha256"] != contract["contract_root_sha256"]:
        raise AssertionError("progress and contract roots differ")
    repo_root = package_root.parents[1]
    expected_batches = {
        item["sequence"]: item for item in contract["execution"]["serial_order"]
    }
    batches = []
    seen_sequences = set()
    for batch in progress["accepted_batches"]:
        sequence = batch["sequence"]
        if sequence in seen_sequences or sequence not in expected_batches:
            raise AssertionError("duplicate or unknown accepted batch sequence")
        seen_sequences.add(sequence)
        expected = expected_batches[sequence]
        if any(batch.get(key) != value for key, value in expected.items()):
            raise AssertionError("accepted batch metadata differs from frozen order")
        result_dir = (repo_root / batch["path"]).resolve()
        if not result_dir.is_relative_to(package_root.resolve()):
            raise AssertionError("accepted batch artifact is outside the package root")
        metadata_path = result_dir / "metadata.json"
        results_path = result_dir / "results.jsonl"
        if not metadata_path.is_file() or not results_path.is_file():
            raise AssertionError("accepted batch artifact is missing")
        rows = _read_rows(results_path)
        if len(rows) != batch["attempts"]:
            raise AssertionError("accepted batch row count differs from progress")
        metadata = json.loads(metadata_path.read_text())
        env_args = metadata.get("env_args", {})
        sampling = metadata.get("sampling_args", {})
        if contract["schema_version"] == "hedgemony-openai-reasoning-budget-contract-v1":
            if (
                metadata.get("model") != contract["model"]["id"]
                or env_args.get("suite") != contract["suite"]["name"]
                or env_args.get("prompt_condition")
                != contract["suite"]["prompt_condition"]
                or env_args.get("start_example") != batch["start_example"]
                or sampling.get("reasoning_effort") != batch["reasoning_effort"]
                or sampling.get("max_tokens") != batch["maximum_output_tokens"]
            ):
                raise AssertionError("reasoning-budget runtime metadata differs from contract")
        elif (
            metadata.get("model") != batch["model"]
            or env_args.get("suite") != contract["suite"]
            or env_args.get("prompt_condition") != batch["prompt_condition"]
            or env_args.get("start_example") != batch["start_example"]
            or sampling.get("reasoning_effort")
            != contract["request_envelope"]["reasoning_effort"]
            or sampling.get("max_tokens")
            != contract["request_envelope"]["maximum_output_tokens"]
        ):
            raise AssertionError("construct-v2 runtime metadata differs from contract")
        recompute_rows(rows)
        batches.append(
            {
                **batch,
                "metadata_sha256": _sha256(metadata_path),
                "results_sha256": _sha256(results_path),
            }
        )
    return {
        "schema_version": "hedgemony-prospective-batch-registry-v1",
        "contract_root_sha256": contract["contract_root_sha256"],
        "accepted_batches": batches,
        "stopped_conditions": progress.get(
            "stopped_conditions", progress.get("stopped_arms", [])
        ),
        "recorded_cost_usd": progress["recorded_cost_usd"],
    }
