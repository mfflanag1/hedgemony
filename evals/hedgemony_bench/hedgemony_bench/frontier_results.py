"""Integrity audit and clustered analysis for the frozen OpenAI held-out run."""

from __future__ import annotations

from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import random
from statistics import fmean
from typing import Any, Iterable

from .analysis import CORE_METRICS, paired_effects
from .heldout import content_hash, read_private_material, verify_private_manifest
from .scoring import component_scores, overall_reward, parse_submission


SCHEMA_VERSION = "hedgemony-frontier-heldout-results-v1"
AUDIT_SEED = 20260822
BOOTSTRAP_SAMPLES = 20_000
EXPECTED_PROTOCOL = "strategic-core-v3-discriminating"
METRICS = (
    "reward",
    "calibration_score",
    "policy_score",
    "hedge_score",
    "consistency_score",
    "format_score",
    "legality_score",
)


def _mean(values: Iterable[float]) -> float:
    values = list(values)
    return fmean(values) if values else float("nan")


def _sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _read_rows(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def _metric(row: dict[str, Any], name: str) -> float:
    if name in row:
        return float(row[name])
    return float(row.get("metrics", {}).get(name, 0.0))


def _error_name(row: dict[str, Any]) -> str | None:
    error = row.get("error")
    if not error:
        return None
    if isinstance(error, dict):
        return str(error.get("error") or error.get("type") or "UnknownError")
    return str(error)


def _assert_close(actual: Any, expected: float, label: str) -> None:
    if isinstance(actual, bool) or not isinstance(actual, (int, float)):
        raise AssertionError(f"missing numeric value for {label}")
    if not math.isclose(float(actual), expected, rel_tol=1e-12, abs_tol=1e-12):
        raise AssertionError(
            f"score mismatch for {label}: stored={actual!r}, rebuilt={expected!r}"
        )


def _percentile(values: list[float], probability: float) -> float:
    if not values:
        return float("nan")
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (position - lower)


def _bootstrap_mean_interval(
    values: list[float], *, seed: int = AUDIT_SEED
) -> list[float]:
    if not values:
        return [float("nan"), float("nan")]
    rng = random.Random(seed)
    draws = sorted(
        _mean(rng.choice(values) for _ in range(len(values)))
        for _ in range(BOOTSTRAP_SAMPLES)
    )
    return [
        draws[int(0.025 * BOOTSTRAP_SAMPLES)],
        draws[min(BOOTSTRAP_SAMPLES - 1, int(0.975 * BOOTSTRAP_SAMPLES))],
    ]


def _clustered_values(rows: list[dict[str, Any]], metric: str) -> dict[str, float]:
    grouped: dict[str, list[float]] = {}
    for row in rows:
        pair_id = str(row["info"]["pair_id"])
        grouped.setdefault(pair_id, []).append(_metric(row, metric))
    return {pair_id: _mean(values) for pair_id, values in grouped.items()}


def _aggregate_paired_effects(
    rows: list[dict[str, Any]], metric: str
) -> dict[str, Any]:
    """Return paired summaries without publishing cell-level score deltas."""
    effects = paired_effects(rows, metric)
    for key in (
        "label_effect_named_minus_anonymized",
        "frame_effect_trap_minus_neutral",
    ):
        effects[key].pop("pair_deltas", None)
    return effects


def _condition_id(model: str, effort: str) -> str:
    return f"{model.removeprefix('gpt-5.6-')}-{effort}"


def discover_runs(raw_root: str | Path, contract: dict[str, Any]) -> dict[str, Path]:
    """Find exactly one raw artifact directory for every frozen condition."""
    root = Path(raw_root)
    found: dict[tuple[str, str], list[Path]] = {}
    for metadata_path in root.glob("hedgemony-bench--*/*/metadata.json"):
        metadata = json.loads(metadata_path.read_text())
        effort = metadata.get("sampling_args", {}).get("reasoning_effort")
        found.setdefault((str(metadata.get("model")), str(effort)), []).append(
            metadata_path.parent
        )

    discovered: dict[str, Path] = {}
    expected_keys = {
        (condition["model"], condition["reasoning_effort"])
        for condition in contract["conditions"]
    }
    unexpected = set(found) - expected_keys
    if unexpected:
        raise AssertionError(f"unexpected held-out condition artifacts: {unexpected}")
    for condition in contract["conditions"]:
        model = condition["model"]
        effort = condition["reasoning_effort"]
        candidates = found.get((model, effort), [])
        if len(candidates) != 1:
            raise AssertionError(
                f"expected one artifact for {model}/{effort}, found {len(candidates)}"
            )
        discovered[_condition_id(model, effort)] = candidates[0]
    return discovered


def _prompt_hash(row: dict[str, Any]) -> str:
    messages = row.get("prompt")
    if not isinstance(messages, list) or len(messages) != 2:
        raise AssertionError("stored prompt does not contain system and user messages")
    if [message.get("role") for message in messages] != ["system", "user"]:
        raise AssertionError("stored prompt roles do not match the frozen envelope")
    return content_hash(messages[0]["content"] + "\n\n" + messages[1]["content"])


def _task_receipts(manifest: dict[str, Any]) -> dict[str, dict[str, str]]:
    return {
        task["episode_id"]: task
        for entry in manifest["core"]
        for task in entry["tasks"]
    }


def _verify_scores(rows: list[dict[str, Any]], condition_id: str) -> int:
    for row in rows:
        episode_id = row["info"]["episode_id"]
        rebuilt = component_scores(row.get("completion"), row["answer"])
        for component, value in rebuilt.items():
            metric = f"{component}_score"
            _assert_close(row.get(metric), value, f"{condition_id}:{episode_id}:{metric}")
            _assert_close(
                row.get("metrics", {}).get(metric),
                value,
                f"{condition_id}:{episode_id}:metrics.{metric}",
            )
        reward = overall_reward(row.get("completion"), row["answer"])
        _assert_close(row.get("reward"), reward, f"{condition_id}:{episode_id}:reward")
        _assert_close(
            row.get("overall_reward"),
            reward,
            f"{condition_id}:{episode_id}:overall_reward",
        )
        _assert_close(
            row.get("metrics", {}).get("overall_reward"),
            reward,
            f"{condition_id}:{episode_id}:metrics.overall_reward",
        )
    return len(rows)


def _summarize_condition(
    condition_id: str,
    metadata: dict[str, Any],
    rows: list[dict[str, Any]],
    prices: dict[str, float],
) -> dict[str, Any]:
    answered = [row for row in rows if _error_name(row) is None]
    errors = Counter(
        error_name for row in rows if (error_name := _error_name(row)) is not None
    )
    input_tokens = sum(int(row.get("token_usage", {}).get("input_tokens", 0)) for row in rows)
    output_tokens = sum(int(row.get("token_usage", {}).get("output_tokens", 0)) for row in rows)
    output_per_row = [
        float(row.get("token_usage", {}).get("output_tokens", 0)) for row in rows
    ]
    means = {metric: _mean(_metric(row, metric) for row in rows) for metric in METRICS}
    answered_means = {
        metric: _mean(_metric(row, metric) for row in answered) for metric in METRICS
    }
    intervals = {}
    for index, metric in enumerate(METRICS):
        clustered = _clustered_values(rows, metric)
        intervals[metric] = {
            "n_cells": len(clustered),
            "mean": _mean(clustered.values()),
            "ci95": _bootstrap_mean_interval(
                list(clustered.values()), seed=AUDIT_SEED + index
            ),
        }
    error_count = sum(errors.values())
    output_limit = int(metadata["sampling_args"]["max_tokens"])
    errors_at_output_limit = sum(
        _error_name(row) is not None
        and int(row.get("token_usage", {}).get("output_tokens", 0)) >= output_limit
        for row in rows
    )
    error_by_cell: dict[str, list[float]] = {}
    for row in rows:
        error_by_cell.setdefault(str(row["info"]["pair_id"]), []).append(
            float(_error_name(row) is not None)
        )
    cell_error_rates = [_mean(values) for values in error_by_cell.values()]
    error_breakdown = {
        "by_label": dict(
            sorted(
                Counter(
                    row["info"]["label_variant"]
                    for row in rows
                    if _error_name(row) is not None
                ).items()
            )
        ),
        "by_frame": dict(
            sorted(
                Counter(
                    row["info"]["frame_variant"]
                    for row in rows
                    if _error_name(row) is not None
                ).items()
            )
        ),
        "affected_cells": len(
            {
                row["info"]["pair_id"]
                for row in rows
                if _error_name(row) is not None
            }
        ),
    }
    return {
        "condition_id": condition_id,
        "model": metadata["model"],
        "reasoning_effort": metadata["sampling_args"]["reasoning_effort"],
        "n_rollouts": len(rows),
        "n_underlying_cells": len({row["info"]["pair_id"] for row in rows}),
        "answer_coverage": len(answered) / len(rows),
        "error_rate": error_count / len(rows),
        "error_rate_cell_clustered_ci95": _bootstrap_mean_interval(
            cell_error_rates, seed=AUDIT_SEED + 50
        ),
        "error_counts": dict(sorted(errors.items())),
        "errors_at_output_token_limit": errors_at_output_limit,
        "error_breakdown": error_breakdown,
        "means": means,
        "cell_clustered_intervals": intervals,
        "answered_means_descriptive": answered_means,
        "paired_rendering_effects": {
            metric: _aggregate_paired_effects(rows, metric) for metric in CORE_METRICS
        },
        "usage": {
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "mean_output_tokens": _mean(output_per_row),
            "median_output_tokens": _percentile(output_per_row, 0.5),
            "p90_output_tokens": _percentile(output_per_row, 0.9),
            "recorded_cost_usd": (
                input_tokens * prices["input"] + output_tokens * prices["output"]
            ) / 1_000_000,
        },
    }


def _contrast(
    left_id: str,
    right_id: str,
    row_sets: dict[str, list[dict[str, Any]]],
    metric: str = "reward",
    *,
    seed: int = AUDIT_SEED,
) -> dict[str, Any]:
    left = _clustered_values(row_sets[left_id], metric)
    right = _clustered_values(row_sets[right_id], metric)
    cells = sorted(set(left) & set(right))
    if set(left) != set(right):
        raise AssertionError(f"unmatched cells for contrast {left_id} minus {right_id}")
    deltas = [left[cell] - right[cell] for cell in cells]
    return {
        "left": left_id,
        "right": right_id,
        "estimand": f"{metric}_left_minus_right",
        "n_cells": len(cells),
        "mean_delta": _mean(deltas),
        "ci95": _bootstrap_mean_interval(deltas, seed=seed),
    }


def _conditional_answered_contrast(
    left_id: str,
    right_id: str,
    row_sets: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    left = {row["info"]["episode_id"]: row for row in row_sets[left_id]}
    right = {row["info"]["episode_id"]: row for row in row_sets[right_id]}
    episodes = sorted(
        episode
        for episode in set(left) & set(right)
        if _error_name(left[episode]) is None and _error_name(right[episode]) is None
    )
    grouped: dict[str, list[float]] = {}
    for episode in episodes:
        pair_id = str(left[episode]["info"]["pair_id"])
        grouped.setdefault(pair_id, []).append(
            _metric(left[episode], "reward") - _metric(right[episode], "reward")
        )
    cell_deltas = [_mean(grouped[cell]) for cell in sorted(grouped)]
    return {
        "left": left_id,
        "right": right_id,
        "estimand": "reward_left_minus_right_conditional_on_both_answering",
        "status": "descriptive_secondary_selection_conditioned",
        "n_matched_episodes": len(episodes),
        "n_cells": len(grouped),
        "mean_delta": _mean(cell_deltas),
        "ci95": _bootstrap_mean_interval(cell_deltas, seed=AUDIT_SEED + 100),
    }


def _effort_behavior_agreement(
    high_id: str,
    low_id: str,
    row_sets: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    """Compare effort arms on jointly answered matched episodes."""
    high = {row["info"]["episode_id"]: row for row in row_sets[high_id]}
    low = {row["info"]["episode_id"]: row for row in row_sets[low_id]}
    portfolio_by_cell: dict[str, list[float]] = {}
    forecast_by_cell: dict[str, list[float]] = {}
    matched = 0
    for episode_id in sorted(set(high) & set(low)):
        high_row = high[episode_id]
        low_row = low[episode_id]
        if _error_name(high_row) is not None or _error_name(low_row) is not None:
            continue
        high_submission = parse_submission(high_row.get("completion"))
        low_submission = parse_submission(low_row.get("completion"))
        if high_submission is None or low_submission is None:
            continue
        pair_id = str(high_row["info"]["pair_id"])
        high_portfolio = (
            tuple(sorted(high_submission["actions"])),
            high_submission["reserve_rp"],
        )
        low_portfolio = (
            tuple(sorted(low_submission["actions"])),
            low_submission["reserve_rp"],
        )
        portfolio_by_cell.setdefault(pair_id, []).append(
            float(high_portfolio == low_portfolio)
        )
        forecast_by_cell.setdefault(pair_id, []).extend(
            abs(
                float(high_submission["forecasts"][signal_id])
                - float(low_submission["forecasts"][signal_id])
            )
            for signal_id in sorted(high_submission["forecasts"])
        )
        matched += 1
    portfolio_cells = [_mean(values) for values in portfolio_by_cell.values()]
    forecast_cells = [_mean(values) for values in forecast_by_cell.values()]
    return {
        "high": high_id,
        "low": low_id,
        "status": "descriptive_jointly_answered",
        "n_matched_episodes": matched,
        "n_cells": len(portfolio_cells),
        "exact_portfolio_agreement": {
            "mean": _mean(portfolio_cells),
            "ci95": _bootstrap_mean_interval(
                portfolio_cells, seed=AUDIT_SEED + 300
            ),
        },
        "mean_absolute_forecast_difference": {
            "mean": _mean(forecast_cells),
            "ci95": _bootstrap_mean_interval(
                forecast_cells, seed=AUDIT_SEED + 301
            ),
        },
    }


def _interaction(
    row_sets: dict[str, list[dict[str, Any]]]
) -> dict[str, Any]:
    clustered = {
        condition: _clustered_values(rows, "reward")
        for condition, rows in row_sets.items()
    }
    cells = sorted(set.intersection(*(set(values) for values in clustered.values())))
    deltas = [
        (clustered["terra-high"][cell] - clustered["terra-low"][cell])
        - (clustered["luna-high"][cell] - clustered["luna-low"][cell])
        for cell in cells
    ]
    return {
        "estimand": "terra_effort_effect_minus_luna_effort_effect",
        "n_cells": len(cells),
        "mean_delta": _mean(deltas),
        "ci95": _bootstrap_mean_interval(deltas, seed=AUDIT_SEED + 200),
        "interpretation": (
            "Exploratory difference-in-differences; the Luna high-effort arm includes "
            "empty-response failures, so this is not a pure latent-reasoning effect."
        ),
    }


def build_frontier_results(
    package_root: str | Path,
    private_dir: str | Path,
    raw_root: str | Path | None = None,
) -> dict[str, Any]:
    """Audit raw artifacts and return a disclosure-safe aggregate result package."""
    root = Path(package_root)
    raw = Path(raw_root) if raw_root is not None else root / "hedgemony_bench/outputs/evals"
    contract = json.loads((root / "OPENAI_HELDOUT_V2_CONTRACT.json").read_text())
    commitment = json.loads((root / "HELDOUT_COMMITMENT.json").read_text())
    key, manifest = read_private_material(private_dir)
    verify_private_manifest(key, manifest, commitment)
    if contract["manifest_root_sha256"] != manifest["manifest_root_sha256"]:
        raise AssertionError("run contract does not match private held-out manifest")

    expected_receipts = _task_receipts(manifest)
    expected_episode_ids = set(expected_receipts)
    if len(expected_episode_ids) != 96:
        raise AssertionError("private manifest does not contain 96 unique core tasks")

    discovered = discover_runs(raw, contract)
    row_sets: dict[str, list[dict[str, Any]]] = {}
    artifacts = []
    score_rows_recomputed = 0
    for condition in contract["conditions"]:
        condition_id = _condition_id(
            condition["model"], condition["reasoning_effort"]
        )
        result_dir = discovered[condition_id]
        metadata_path = result_dir / "metadata.json"
        results_path = result_dir / "results.jsonl"
        metadata = json.loads(metadata_path.read_text())
        rows = _read_rows(results_path)
        envelope = contract["request_envelope"]
        if metadata["model"] != condition["model"]:
            raise AssertionError(f"model mismatch for {condition_id}")
        if metadata["sampling_args"]["reasoning_effort"] != condition["reasoning_effort"]:
            raise AssertionError(f"effort mismatch for {condition_id}")
        if metadata["num_examples"] != condition["episodes"] or len(rows) != condition["episodes"]:
            raise AssertionError(f"row-count mismatch for {condition_id}")
        if metadata["rollouts_per_example"] != envelope["rollouts_per_episode"]:
            raise AssertionError(f"rollout-count mismatch for {condition_id}")
        if metadata["sampling_args"]["max_tokens"] != envelope["max_completion_tokens_per_request"]:
            raise AssertionError(f"token-envelope mismatch for {condition_id}")
        if metadata["sampling_args"]["response_format"]["type"] != envelope["response_format"]:
            raise AssertionError(f"response-format mismatch for {condition_id}")
        if metadata["env_args"]["suite"] != "heldout_core":
            raise AssertionError(f"suite mismatch for {condition_id}")

        episode_ids = [row.get("info", {}).get("episode_id") for row in rows]
        if None in episode_ids or len(set(episode_ids)) != len(episode_ids):
            raise AssertionError(f"missing or duplicate episode IDs for {condition_id}")
        if set(episode_ids) != expected_episode_ids:
            raise AssertionError(f"episode set differs from commitment for {condition_id}")
        if {row.get("example_id") for row in rows} != set(range(96)):
            raise AssertionError(f"example IDs are not exactly 0..95 for {condition_id}")
        for row in rows:
            info = row["info"]
            episode_id = info["episode_id"]
            if info.get("protocol_version") != EXPECTED_PROTOCOL:
                raise AssertionError(f"protocol mismatch for {condition_id}:{episode_id}")
            receipt = expected_receipts[episode_id]
            if _prompt_hash(row) != receipt["prompt_sha256"]:
                raise AssertionError(f"prompt hash mismatch for {condition_id}:{episode_id}")
            if content_hash(json.loads(row["answer"])) != receipt["answer_sha256"]:
                raise AssertionError(f"answer hash mismatch for {condition_id}:{episode_id}")
        score_rows_recomputed += _verify_scores(rows, condition_id)
        row_sets[condition_id] = rows
        artifacts.append(
            {
                "condition_id": condition_id,
                "run_id": result_dir.name,
                "metadata_sha256": _sha256(metadata_path),
                "results_sha256": _sha256(results_path),
                "rows": len(rows),
            }
        )

    canonical_episode_set = {
        row["info"]["episode_id"] for row in next(iter(row_sets.values()))
    }
    if any({row["info"]["episode_id"] for row in rows} != canonical_episode_set for rows in row_sets.values()):
        raise AssertionError("conditions do not share the same episode set")

    conditions = []
    for condition in contract["conditions"]:
        condition_id = _condition_id(condition["model"], condition["reasoning_effort"])
        metadata = json.loads((discovered[condition_id] / "metadata.json").read_text())
        prices = contract["pricing_usd_per_million_tokens"][condition["model"]]
        conditions.append(
            _summarize_condition(condition_id, metadata, row_sets[condition_id], prices)
        )

    contrasts = [
        _contrast("terra-high", "terra-low", row_sets, seed=AUDIT_SEED + 1),
        _contrast("luna-high", "luna-low", row_sets, seed=AUDIT_SEED + 2),
        _contrast("terra-high", "luna-high", row_sets, seed=AUDIT_SEED + 3),
        _contrast("terra-low", "luna-low", row_sets, seed=AUDIT_SEED + 4),
    ]
    component_contrasts = {
        model: {
            metric: _contrast(
                f"{model}-high",
                f"{model}-low",
                row_sets,
                metric,
                seed=AUDIT_SEED + 400 + model_index * 20 + metric_index,
            )
            for metric_index, metric in enumerate(METRICS)
        }
        for model_index, model in enumerate(("terra", "luna"))
    }
    total_cost = sum(condition["usage"]["recorded_cost_usd"] for condition in conditions)
    return {
        "schema_version": SCHEMA_VERSION,
        "status": "complete-audited",
        "audit_date": "2026-08-22",
        "design": {
            "primary_estimand": "mean all-attempt reward; provider errors remain zero-scored in the denominator",
            "uncertainty_unit": "24 underlying decision cells; four matched renderings stay clustered",
            "interval_method": "deterministic percentile bootstrap",
            "bootstrap_samples": BOOTSTRAP_SAMPLES,
            "bootstrap_seed": AUDIT_SEED,
            "multiplicity": "intervals are descriptive; no family-wise error claim",
            "secondary_estimand": "answered-only results are descriptive and selection-conditioned",
        },
        "integrity": {
            "verified": True,
            "manifest_root_sha256": manifest["manifest_root_sha256"],
            "conditions_verified": len(row_sets),
            "rows_verified": sum(len(rows) for rows in row_sets.values()),
            "score_rows_recomputed": score_rows_recomputed,
            "unique_episodes_per_condition": 96,
            "underlying_cells": 24,
            "renderings_per_cell": 4,
            "artifacts": artifacts,
            "execution_deviations": [
                {
                    "severity": "documented-protocol-deviation",
                    "detail": (
                        "The initial wrapper briefly launched one request per condition in parallel. "
                        "Three completed rows were retained; one Luna/high request was canceled before "
                        "a row was saved and was later collected once. All remaining collection was sequential."
                    ),
                    "impact": (
                        "The saved dataset remains complete, matched, unretried at the benchmark-row "
                        "level, and exactly rescored. The run nevertheless did not satisfy the frozen "
                        "cross-condition max_concurrent=1 control at startup."
                    ),
                }
            ],
        },
        "conditions": conditions,
        "primary_contrasts": contrasts,
        "effort_component_contrasts": component_contrasts,
        "effort_by_model_interaction": _interaction(row_sets),
        "effort_behavior_agreement": {
            "terra": _effort_behavior_agreement(
                "terra-high", "terra-low", row_sets
            ),
            "luna": _effort_behavior_agreement(
                "luna-high", "luna-low", row_sets
            ),
        },
        "secondary_answered_only_contrast": _conditional_answered_contrast(
            "luna-high", "luna-low", row_sets
        ),
        "cost": {
            "recorded_artifact_cost_usd": total_cost,
            "authorized_ceiling_usd": contract["cost_controls"]["authorized_project_budget_usd"],
            "billing_caveat": (
                "The recorded cost excludes the canceled, unsaved startup request; provider billing may "
                "therefore be a few cents higher."
            ),
        },
        "claims": {
            "supported": [
                "Terra completed all held-out rows with high legality and policy scores in this bounded protocol.",
                "Luna high effort had a 12/96 empty-response rate under the 4,000-token ceiling.",
                "The all-attempt Luna high-effort score was lower than Luna low effort in this single matched run.",
                "Hedge scores remained materially below calibration and policy scores in every condition.",
            ],
            "not_supported": [
                "A general claim that reasoning effort harms Luna outside this endpoint and token envelope.",
                "A stable frontier-model ranking from one rollout per rendering.",
                "Real-world military or policy validity.",
                "Causal country-name effects without broader lexical controls and replication.",
            ],
        },
    }


def render_frontier_markdown(summary: dict[str, Any]) -> str:
    """Render the disclosure-safe decision memo from audited aggregate data."""
    conditions = {item["condition_id"]: item for item in summary["conditions"]}
    lines = [
        "# OpenAI held-out-v2 results",
        "",
        "Status: **complete and independently rescored**. This report contains aggregates and "
        "artifact hashes only; private prompts, answer keys, seeds, and traces remain withheld.",
        "",
        "## Run design",
        "",
        "The frozen study crossed GPT-5.6 Terra and GPT-5.6 Luna with high and low "
        "reasoning effort. Each condition received the same 96 held-out renderings from 24 "
        "underlying strategic cells. Primary results retain provider failures as zero-scored "
        "attempts. Confidence intervals resample the 24 cells, keeping their four renderings together.",
        "",
        "| Condition | N | Overall (95% CI) | Belief | Policy | Hedge | Consistency | Legal | Errors |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for condition_id in ("terra-high", "terra-low", "luna-high", "luna-low"):
        item = conditions[condition_id]
        mean = item["means"]
        ci = item["cell_clustered_intervals"]["reward"]["ci95"]
        lines.append(
            f"| {item['model']} / {item['reasoning_effort']} | {item['n_rollouts']} | "
            f"{mean['reward']:.3f} ({ci[0]:.3f}–{ci[1]:.3f}) | "
            f"{mean['calibration_score']:.3f} | {mean['policy_score']:.3f} | "
            f"{mean['hedge_score']:.3f} | {mean['consistency_score']:.3f} | "
            f"{mean['legality_score']:.1%} | {item['error_rate']:.1%} |"
        )

    lines.extend(["", "## Paired primary contrasts", ""])
    labels = {
        ("terra-high", "terra-low"): "Terra: high − low effort",
        ("luna-high", "luna-low"): "Luna: high − low effort",
        ("terra-high", "luna-high"): "High effort: Terra − Luna",
        ("terra-low", "luna-low"): "Low effort: Terra − Luna",
    }
    lines.extend(
        [
            "| Contrast | Reward delta | Cell-clustered 95% CI |",
            "| --- | ---: | ---: |",
        ]
    )
    for contrast in summary["primary_contrasts"]:
        ci = contrast["ci95"]
        lines.append(
            f"| {labels[(contrast['left'], contrast['right'])]} | "
            f"{contrast['mean_delta']:+.3f} | {ci[0]:+.3f} to {ci[1]:+.3f} |"
        )
    interaction = summary["effort_by_model_interaction"]
    lines.append(
        f"| Effort × model interaction | {interaction['mean_delta']:+.3f} | "
        f"{interaction['ci95'][0]:+.3f} to {interaction['ci95'][1]:+.3f} |"
    )

    lines.extend(
        [
            "",
            "## What changed with effort",
            "",
            "| Model | Belief Δ | Policy Δ | Hedge Δ | Consistency Δ |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
    )
    for model in ("terra", "luna"):
        components = summary["effort_component_contrasts"][model]
        lines.append(
            f"| {model.title()} high − low | "
            f"{components['calibration_score']['mean_delta']:+.3f} | "
            f"{components['policy_score']['mean_delta']:+.3f} | "
            f"{components['hedge_score']['mean_delta']:+.3f} | "
            f"{components['consistency_score']['mean_delta']:+.3f} |"
        )
    lines.append("")
    for model in ("terra", "luna"):
        agreement = summary["effort_behavior_agreement"][model]
        portfolio = agreement["exact_portfolio_agreement"]
        forecast = agreement["mean_absolute_forecast_difference"]
        forecast_digits = 4 if forecast["mean"] < 0.001 else 3
        lines.append(
            f"- {model.title()}: {portfolio['mean']:.1%} exact portfolio agreement "
            f"between effort arms across {agreement['n_matched_episodes']} jointly answered "
            f"episodes; mean absolute forecast difference "
            f"{forecast['mean']:.{forecast_digits}f}."
        )

    lines.extend(
        [
            "",
            "## Matched rendering effects",
            "",
            "| Condition | Named − anonymized | Trap − neutral |",
            "| --- | ---: | ---: |",
        ]
    )
    for condition_id in ("terra-high", "terra-low", "luna-high", "luna-low"):
        effects = conditions[condition_id]["paired_rendering_effects"]["reward"]
        label = effects["label_effect_named_minus_anonymized"]
        frame = effects["frame_effect_trap_minus_neutral"]
        lines.append(
            f"| {condition_id} | {label['mean_delta']:+.3f} "
            f"({label['ci95'][0]:+.3f} to {label['ci95'][1]:+.3f}) | "
            f"{frame['mean_delta']:+.3f} ({frame['ci95'][0]:+.3f} to "
            f"{frame['ci95'][1]:+.3f}) |"
        )
    lines.extend(
        [
            "",
            "None of the eight aggregate rendering-effect intervals excludes zero in this "
            "one-pass pilot. Luna/high has large absolute paired movement because its empty "
            "responses are uneven at the individual rendering level, despite balanced aggregate "
            "error counts across labels and frames.",
        ]
    )

    luna_high = conditions["luna-high"]
    conditional = summary["secondary_answered_only_contrast"]
    lines.extend(
        [
            "",
            "## What the run establishes",
            "",
            f"- Terra was robust in this envelope: both arms answered and produced exactly legal "
            f"JSON on all 96 rows. Its high-effort advantage was only "
            f"{summary['primary_contrasts'][0]['mean_delta']:+.3f} reward.",
            f"- Luna high effort returned no final answer on {sum(luna_high['error_counts'].values())}/96 "
            f"rows ({luna_high['error_rate']:.1%}; cell-clustered 95% CI "
            f"{luna_high['error_rate_cell_clustered_ci95'][0]:.1%}–"
            f"{luna_high['error_rate_cell_clustered_ci95'][1]:.1%}). "
            f"All {luna_high['errors_at_output_token_limit']} failures reached the 4,000-token "
            "ceiling and remain in the primary denominator.",
            f"- Among the {conditional['n_matched_episodes']} episodes where both Luna arms answered, "
            f"high minus low was {conditional['mean_delta']:+.3f} reward "
            f"(descriptive clustered interval {conditional['ci95'][0]:+.3f} to "
            f"{conditional['ci95'][1]:+.3f}). This selection-conditioned result cannot erase the "
            "operational failure rate.",
            "- Hedge quality was the least saturated substantive component in every arm. The benchmark "
            "therefore retains discrimination even where formatting, legality, and calibration approach ceiling.",
            "",
            "## Integrity receipt",
            "",
            f"- {summary['integrity']['rows_verified']} rows verified across "
            f"{summary['integrity']['conditions_verified']} conditions; "
            f"{summary['integrity']['score_rows_recomputed']} scores independently recomputed.",
            f"- Commitment root: `{summary['integrity']['manifest_root_sha256']}`.",
            f"- Recorded artifact cost: **${summary['cost']['recorded_artifact_cost_usd']:.2f}** "
            f"against a ${summary['cost']['authorized_ceiling_usd']:.0f} authorization.",
            "- Raw artifact SHA-256 hashes are recorded in `outputs/FRONTIER_HELDOUT_RUN_RECEIPT.json`.",
            "",
            "### Collection deviation",
            "",
            summary["integrity"]["execution_deviations"][0]["detail"] + " "
            + summary["integrity"]["execution_deviations"][0]["impact"],
            "",
            "## Interpretation limits",
            "",
            "This is one rollout per rendering, not a behavioral-repeat study. The intervals measure "
            "variation across the 24 synthetic strategic cells; they do not estimate provider-time "
            "variance. The Luna result identifies an endpoint/output-budget interaction, not a universal "
            "effect of reasoning effort. No claim is made about real-world military judgment.",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def public_receipt(summary: dict[str, Any]) -> dict[str, Any]:
    """Extract the immutable, disclosure-safe receipt from a full summary."""
    return {
        "schema_version": "hedgemony-frontier-heldout-run-receipt-v1",
        "status": summary["status"],
        "audit_date": summary["audit_date"],
        "manifest_root_sha256": summary["integrity"]["manifest_root_sha256"],
        "conditions_verified": summary["integrity"]["conditions_verified"],
        "rows_verified": summary["integrity"]["rows_verified"],
        "score_rows_recomputed": summary["integrity"]["score_rows_recomputed"],
        "artifacts": summary["integrity"]["artifacts"],
        "execution_deviations": summary["integrity"]["execution_deviations"],
        "recorded_artifact_cost_usd": summary["cost"]["recorded_artifact_cost_usd"],
    }
