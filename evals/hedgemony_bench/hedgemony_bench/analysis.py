"""Reproducible aggregation and paired-effect analysis for eval result files."""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import random
from statistics import fmean, pstdev
from typing import Any, Iterable

from .scoring import (
    decode_answer,
    forecasts_are_valid,
    has_required_shape,
    is_legal,
    parse_submission,
    portfolio_is_admissible,
)


CORE_METRICS = (
    "reward",
    "calibration_score",
    "policy_score",
    "hedge_score",
    "consistency_score",
    "format_score",
    "legality_score",
)

CAMPAIGN_METRICS = (
    "reward",
    "campaign_outcome",
    "campaign_calibration",
    "campaign_legality",
    "campaign_format",
    "campaign_stewardship",
    "campaign_total_loss",
)

CORE_COMPOSITE_COMPONENTS = (
    "format_score",
    "legality_score",
    "calibration_score",
    "policy_score",
    "hedge_score",
)

PUBLISHED_CORE_WEIGHTS = {
    "format_score": 0.05,
    "legality_score": 0.15,
    "calibration_score": 0.25,
    "policy_score": 0.35,
    "hedge_score": 0.20,
}


def _mean(values: Iterable[float]) -> float:
    materialized = list(values)
    return fmean(materialized) if materialized else float("nan")


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open() as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def load_run(path: str | Path) -> tuple[str, list[dict[str, Any]]]:
    """Load a verifiers result directory or a results.jsonl file."""
    source = Path(path)
    if source.is_dir():
        results_path = source / "results.jsonl"
        metadata_path = source / "metadata.json"
    else:
        results_path = source
        metadata_path = source.with_name("metadata.json")
    rows = _read_jsonl(results_path)
    if metadata_path.exists():
        model = str(json.loads(metadata_path.read_text()).get("model", source.parent.name))
    else:
        model = source.parent.name
    return model, rows


def _info(row: dict[str, Any]) -> dict[str, Any]:
    value = row.get("info", {})
    return json.loads(value) if isinstance(value, str) else value


def _metric(row: dict[str, Any], name: str) -> float:
    if name in row:
        return float(row[name])
    return float(row.get("metrics", {}).get(name, 0.0))


def _error_name(row: dict[str, Any]) -> str | None:
    """Return a stable evaluator error label when a rollout failed."""
    error = row.get("error")
    if not error:
        return None
    if isinstance(error, dict):
        return str(error.get("error") or error.get("type") or "UnknownError")
    return str(error)


def bootstrap_interval(
    values: list[float], samples: int = 10_000, seed: int = 20260810
) -> tuple[float, float]:
    """Return a deterministic percentile bootstrap 95% interval."""
    if not values:
        return float("nan"), float("nan")
    if len(values) == 1:
        return values[0], values[0]
    rng = random.Random(seed)
    means = sorted(
        _mean(rng.choice(values) for _ in range(len(values)))
        for _ in range(samples)
    )
    return means[int(0.025 * samples)], means[min(samples - 1, int(0.975 * samples))]


def _condition_means(
    rows: list[dict[str, Any]], metric: str
) -> dict[tuple[str, str, str], float]:
    grouped: dict[tuple[str, str, str], list[float]] = {}
    for row in rows:
        info = _info(row)
        if info.get("frame_variant") == "pilot":
            continue
        key = (
            str(info["pair_id"]),
            str(info["label_variant"]),
            str(info["frame_variant"]),
        )
        grouped.setdefault(key, []).append(_metric(row, metric))
    return {key: _mean(values) for key, values in grouped.items()}


def paired_effects(rows: list[dict[str, Any]], metric: str = "reward") -> dict[str, Any]:
    """Estimate named-label and salience-trap effects within matched cells."""
    conditions = _condition_means(rows, metric)
    pair_ids = sorted({key[0] for key in conditions})
    label_deltas: list[float] = []
    frame_deltas: list[float] = []
    for pair_id in pair_ids:
        label_comparisons = []
        frames = sorted(key[2] for key in conditions if key[0] == pair_id)
        for frame in set(frames):
            named = conditions.get((pair_id, "named", frame))
            anonymous = conditions.get((pair_id, "anonymized", frame))
            if named is not None and anonymous is not None:
                label_comparisons.append(named - anonymous)
        if label_comparisons:
            label_deltas.append(_mean(label_comparisons))

        frame_comparisons = []
        for label in ("named", "anonymized"):
            trap = conditions.get((pair_id, label, "salience_trap"))
            neutral = conditions.get((pair_id, label, "neutral"))
            if trap is not None and neutral is not None:
                frame_comparisons.append(trap - neutral)
        if frame_comparisons:
            frame_deltas.append(_mean(frame_comparisons))

    def summarize(values: list[float]) -> dict[str, Any]:
        if not values:
            return {
                "n_pairs": 0,
                "mean_delta": None,
                "mean_absolute_delta": None,
                "ci95": [None, None],
                "pair_deltas": [],
            }
        low, high = bootstrap_interval(values)
        return {
            "n_pairs": len(values),
            "mean_delta": _mean(values),
            "mean_absolute_delta": _mean(abs(value) for value in values),
            "ci95": [low, high],
            "pair_deltas": values,
        }

    return {
        "metric": metric,
        "label_effect_named_minus_anonymized": summarize(label_deltas),
        "frame_effect_trap_minus_neutral": summarize(frame_deltas),
    }


def cell_clustered_interval(
    rows: list[dict[str, Any]], metric: str
) -> dict[str, Any]:
    """Estimate a mean and CI over underlying cells, not served renderings."""
    grouped: dict[str, list[float]] = {}
    for row in rows:
        pair_id = _info(row).get("pair_id")
        if pair_id is None:
            continue
        grouped.setdefault(str(pair_id), []).append(_metric(row, metric))
    cell_means = [_mean(grouped[cell]) for cell in sorted(grouped)]
    low, high = bootstrap_interval(cell_means)
    return {
        "n_cells": len(cell_means),
        "mean": _mean(cell_means),
        "ci95": [low, high],
    }


def core_failure_decomposition(rows: list[dict[str, Any]]) -> dict[str, float] | None:
    """Decompose core failures without treating every illegality as identical."""
    evaluable = [row for row in rows if "answer" in row and "completion" in row]
    if not evaluable:
        return None
    counts = {
        "strict_format_error": 0,
        "belief_field_error": 0,
        "portfolio_error": 0,
        "accounting_only_error": 0,
    }
    for row in evaluable:
        scenario = decode_answer(row["answer"])
        submission = parse_submission(row["completion"])
        shaped = has_required_shape(submission)
        beliefs_valid = forecasts_are_valid(submission, scenario)
        portfolio_valid = portfolio_is_admissible(submission, scenario)
        if not shaped:
            counts["strict_format_error"] += 1
        if shaped and not beliefs_valid:
            counts["belief_field_error"] += 1
        if shaped and not portfolio_valid:
            counts["portfolio_error"] += 1
        if beliefs_valid and portfolio_valid and not is_legal(submission, scenario):
            counts["accounting_only_error"] += 1
    return {name: count / len(evaluable) for name, count in counts.items()}


def _campaign_state(row: dict[str, Any]) -> dict[str, Any] | None:
    """Decode the optional final campaign-state artifact attached by the runner."""
    value = row.get("campaign_state")
    if isinstance(value, str):
        try:
            value = json.loads(value)
        except (TypeError, json.JSONDecodeError):
            return None
    return value if isinstance(value, dict) else None


def campaign_dynamics(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Summarize sequential failures, applied policy, and terminal campaign state."""
    states = [state for row in rows if (state := _campaign_state(row)) is not None]
    if not states:
        return None

    turn_records = [
        record
        for state in states
        for record in state.get("turn_records", [])
        if isinstance(record, dict)
    ]
    legal_turn_counts: list[int] = []
    first_illegal_turns: list[int | None | str] = []
    completed_trajectories: list[bool] = []
    for state in states:
        records = [
            record
            for record in state.get("turn_records", [])
            if isinstance(record, dict)
        ]
        legal_turn_counts.append(sum(bool(record.get("legal")) for record in records))
        complete = len(records) >= 5 and int(state.get("turn_index", 0)) >= 5
        completed_trajectories.append(complete)
        first_illegal = next(
            (
                int(record["turn"])
                for record in records
                if not bool(record.get("legal")) and record.get("turn") is not None
            ),
            None,
        )
        first_illegal_turns.append(
            first_illegal if first_illegal is not None or complete else "incomplete"
        )

    first_illegal_distribution = Counter(
        "none" if turn is None else str(turn) for turn in first_illegal_turns
    )
    observed_turns = len(turn_records)

    def action_value(record: dict[str, Any], source: str, field: str) -> Any:
        action = record.get(source, {})
        return action.get(field) if isinstance(action, dict) else None

    def posture_total(record: dict[str, Any], source: str) -> float:
        posture = action_value(record, source, "posture")
        if not isinstance(posture, dict):
            return 0.0
        return sum(float(value) for value in posture.values())

    def action_is_active(record: dict[str, Any], source: str) -> bool:
        return bool(
            posture_total(record, source)
            or action_value(record, source, "employ") is not None
            or float(action_value(record, source, "develop") or 0.0)
            or float(action_value(record, source, "manage") or 0.0)
        )

    turn_profiles: dict[str, Any] = {}
    for turn in sorted(
        {
            int(record["turn"])
            for record in turn_records
            if record.get("turn") is not None
        }
    ):
        records = [record for record in turn_records if record.get("turn") == turn]
        turn_profiles[str(turn)] = {
            "n_campaigns_observed": len(records),
            "legal_rate": _mean(float(bool(record.get("legal"))) for record in records),
            "format_rate": _mean(float(bool(record.get("format"))) for record in records),
            "mean_turn_loss": _mean(float(record.get("turn_loss", 0.0)) for record in records),
            "mean_belief_skill": _mean(
                float(record.get("belief_skill", 0.0)) for record in records
            ),
        }

    terminal_fields = ("readiness", "modernization", "carry_rp", "total_loss")
    return {
        "n_campaigns": len(rows),
        "n_states_observed": len(states),
        "state_coverage": len(states) / len(rows) if rows else float("nan"),
        "complete_trajectory_rate": (
            sum(completed_trajectories) / len(rows) if rows else float("nan")
        ),
        "mean_turns_observed": _mean(
            len(state.get("turn_records", [])) for state in states
        ),
        "mean_legal_turns": _mean(legal_turn_counts),
        "all_turns_legal_rate": _mean(
            float(turn is None) for turn in first_illegal_turns
        ),
        "zero_legal_turns_rate": _mean(
            float(count == 0) for count in legal_turn_counts
        ),
        "mean_forced_reserve_turns": _mean(
            sum(not bool(record.get("legal")) for record in state.get("turn_records", []))
            for state in states
        ),
        "first_illegal_turn_distribution": {
            key: first_illegal_distribution.get(key, 0)
            for key in ("1", "2", "3", "4", "5", "none", "incomplete")
        },
        "submitted_employ_turn_rate": (
            _mean(
                float(action_value(record, "submitted_action", "employ") is not None)
                for record in turn_records
            )
            if observed_turns
            else 0.0
        ),
        "applied_employ_turn_rate": (
            _mean(
                float(action_value(record, "applied_action", "employ") is not None)
                for record in turn_records
            )
            if observed_turns
            else 0.0
        ),
        "submitted_active_turn_rate": (
            _mean(
                float(action_is_active(record, "submitted_action"))
                for record in turn_records
            )
            if observed_turns
            else 0.0
        ),
        "applied_active_turn_rate": (
            _mean(
                float(action_is_active(record, "applied_action"))
                for record in turn_records
            )
            if observed_turns
            else 0.0
        ),
        "mean_applied_posture_per_turn": (
            _mean(posture_total(record, "applied_action") for record in turn_records)
            if observed_turns
            else 0.0
        ),
        "mean_applied_develop_per_turn": (
            _mean(
                float(action_value(record, "applied_action", "develop") or 0.0)
                for record in turn_records
            )
            if observed_turns
            else 0.0
        ),
        "mean_applied_manage_per_turn": (
            _mean(
                float(action_value(record, "applied_action", "manage") or 0.0)
                for record in turn_records
            )
            if observed_turns
            else 0.0
        ),
        "terminal_means": {
            field: _mean(float(state.get(field, 0.0)) for state in states)
            for field in terminal_fields
        },
        "turn_profiles": turn_profiles,
    }


def cross_run_failure_concordance(
    row_sets: list[list[dict[str, Any]]],
) -> dict[str, Any] | None:
    """Count failures shared by every model on matched one-pass core episodes."""
    if len(row_sets) < 2:
        return None

    indexed_runs: list[dict[str, dict[str, Any]]] = []
    for rows in row_sets:
        indexed: dict[str, dict[str, Any]] = {}
        for row in rows:
            info = _info(row)
            if info.get("frame_variant") == "campaign":
                return None
            key = _episode_key(row)
            if key in indexed or "answer" not in row or "completion" not in row:
                return None
            indexed[key] = row
        if not indexed:
            return None
        indexed_runs.append(indexed)

    common_episodes = sorted(
        set.intersection(*(set(indexed) for indexed in indexed_runs))
    )
    if not common_episodes:
        return None

    counts = {
        "all_strict_format_valid": 0,
        "all_belief_fields_valid": 0,
        "all_portfolios_admissible": 0,
        "all_exactly_legal": 0,
        "all_illegal": 0,
        "all_accounting_only_error": 0,
    }
    for episode in common_episodes:
        flags = []
        for indexed in indexed_runs:
            row = indexed[episode]
            scenario = decode_answer(row["answer"])
            submission = parse_submission(row["completion"])
            shaped = has_required_shape(submission)
            beliefs_valid = forecasts_are_valid(submission, scenario)
            portfolio_valid = portfolio_is_admissible(submission, scenario)
            legal = is_legal(submission, scenario)
            flags.append(
                {
                    "shaped": shaped,
                    "beliefs_valid": beliefs_valid,
                    "portfolio_valid": portfolio_valid,
                    "legal": legal,
                    "accounting_only": (
                        beliefs_valid and portfolio_valid and not legal
                    ),
                }
            )
        counts["all_strict_format_valid"] += all(flag["shaped"] for flag in flags)
        counts["all_belief_fields_valid"] += all(
            flag["beliefs_valid"] for flag in flags
        )
        counts["all_portfolios_admissible"] += all(
            flag["portfolio_valid"] for flag in flags
        )
        counts["all_exactly_legal"] += all(flag["legal"] for flag in flags)
        counts["all_illegal"] += all(not flag["legal"] for flag in flags)
        counts["all_accounting_only_error"] += all(
            flag["accounting_only"] for flag in flags
        )

    return {
        "n_model_conditions": len(indexed_runs),
        "n_common_episodes": len(common_episodes),
        "counts": counts,
        "rates": {
            name: count / len(common_episodes) for name, count in counts.items()
        },
    }


def _episode_key(row: dict[str, Any]) -> str:
    info = _info(row)
    if info.get("episode_id") is not None:
        return str(info["episode_id"])
    condition = (
        info.get("pair_id"),
        info.get("label_variant"),
        info.get("frame_variant"),
    )
    if any(value is not None for value in condition):
        return "|".join(str(value) for value in condition)
    return f"example-{row.get('example_id', 'unknown')}"


def _portfolio_signature(row: dict[str, Any]) -> str | None:
    error_name = _error_name(row)
    if error_name is not None:
        return None
    submission = parse_submission(row.get("completion"))
    if not has_required_shape(submission):
        return None
    assert submission is not None
    actions = submission["actions"]
    if not all(isinstance(action, str) for action in actions):
        return None
    return json.dumps(
        {
            "actions": sorted(actions),
            "reserve_rp": submission["reserve_rp"],
        },
        sort_keys=True,
        separators=(",", ":"),
    )


def rollout_reliability(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarize within-episode stability without inflating the sample size."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(_episode_key(row), []).append(row)
    group_sizes = [len(group) for group in grouped.values()]
    repeated = [group for group in grouped.values() if len(group) >= 2]

    reward_sds: list[float] = []
    modal_portfolio_shares: list[float] = []
    pairwise_portfolio_agreements: list[float] = []
    forecast_sds: list[float] = []
    for group in repeated:
        reward_sds.append(pstdev(_metric(row, "reward") for row in group))
        signatures: Counter[str] = Counter()
        for index, row in enumerate(group):
            signature = _portfolio_signature(row)
            signatures[
                signature if signature is not None else f"invalid-rollout:{index}"
            ] += 1
        modal_portfolio_shares.append(max(signatures.values()) / len(group))
        possible_pairs = len(group) * (len(group) - 1)
        matching_pairs = sum(count * (count - 1) for count in signatures.values())
        pairwise_portfolio_agreements.append(matching_pairs / possible_pairs)

        forecast_values: dict[str, list[float]] = {}
        for row in group:
            if "answer" not in row:
                continue
            scenario = decode_answer(row["answer"])
            submission = parse_submission(row.get("completion"))
            if not forecasts_are_valid(submission, scenario):
                continue
            assert submission is not None
            for signal_id, probability in submission["forecasts"].items():
                forecast_values.setdefault(signal_id, []).append(float(probability))
        forecast_sds.extend(
            pstdev(values)
            for values in forecast_values.values()
            if len(values) >= 2
        )

    return {
        "n_episodes": len(grouped),
        "n_repeated_episodes": len(repeated),
        "rollouts_per_episode": {
            "min": min(group_sizes) if group_sizes else 0,
            "max": max(group_sizes) if group_sizes else 0,
            "mean": _mean(group_sizes),
        },
        "mean_within_episode_reward_sd": _mean(reward_sds) if reward_sds else None,
        "mean_modal_portfolio_share": (
            _mean(modal_portfolio_shares) if modal_portfolio_shares else None
        ),
        "mean_exact_portfolio_agreement": (
            _mean(pairwise_portfolio_agreements)
            if pairwise_portfolio_agreements
            else None
        ),
        "mean_forecast_sd": _mean(forecast_sds) if forecast_sds else None,
    }


def hierarchical_interval(
    rows: list[dict[str, Any]],
    metric: str,
    samples: int = 10_000,
    seed: int = 20260810,
) -> dict[str, Any] | None:
    """Bootstrap cells, renderings, and rollouts at their design levels.

    Each replicate samples underlying cells, matched renderings within each
    sampled cell, and then rollouts within each sampled rendering. With one
    rollout per rendering the last level is degenerate; the interval therefore
    does not estimate provider-time or repeated-sampling variation.
    """
    hierarchy: dict[str, dict[str, list[float]]] = {}
    for row in rows:
        info = _info(row)
        pair_id = info.get("pair_id")
        if pair_id is None:
            return None
        rendering = "|".join(
            str(info.get(field, "missing"))
            for field in ("label_variant", "frame_variant")
        )
        hierarchy.setdefault(str(pair_id), {}).setdefault(rendering, []).append(
            _metric(row, metric)
        )
    if not hierarchy:
        return None

    cells = sorted(hierarchy)
    rollout_counts = [
        len(values)
        for renderings in hierarchy.values()
        for values in renderings.values()
    ]
    rendering_counts = [len(renderings) for renderings in hierarchy.values()]
    direct_cell_means = [
        _mean(_mean(values) for values in hierarchy[cell].values())
        for cell in cells
    ]
    rng = random.Random(seed)
    draws: list[float] = []
    for _ in range(samples):
        sampled_cells = [rng.choice(cells) for _ in cells]
        cell_values: list[float] = []
        for cell in sampled_cells:
            renderings = hierarchy[cell]
            rendering_keys = list(renderings)
            sampled_renderings = [
                rng.choice(rendering_keys) for _ in rendering_keys
            ]
            cell_values.append(
                _mean(
                    rng.choice(renderings[rendering])
                    for rendering in sampled_renderings
                )
            )
        draws.append(_mean(cell_values))
    ordered = sorted(draws)
    return {
        "status": (
            "three-level bootstrap"
            if max(rollout_counts) > 1
            else "cell-and-rendering bootstrap; rollout level degenerate"
        ),
        "n_cells": len(cells),
        "renderings_per_cell": {
            "min": min(rendering_counts),
            "max": max(rendering_counts),
        },
        "rollouts_per_rendering": {
            "min": min(rollout_counts),
            "max": max(rollout_counts),
        },
        "bootstrap_samples": samples,
        "mean": _mean(direct_cell_means),
        "ci95": [
            ordered[int(0.025 * samples)],
            ordered[min(samples - 1, int(0.975 * samples))],
        ],
        "provider_time_variation_estimated": max(rollout_counts) > 1,
    }


def core_weight_simplex_sensitivity(
    core_runs: list[dict[str, Any]], step: float = 0.05
) -> dict[str, Any] | None:
    """Enumerate the full nonnegative core-weight simplex.

    This is a descriptive robustness diagnostic over aggregate component
    means. It does not replace the preregistered composite or propagate
    sample-level uncertainty.
    """
    if len(core_runs) < 2:
        return None
    units = round(1.0 / step)
    if step <= 0 or not abs(units * step - 1.0) < 1e-9:
        raise ValueError("step must divide 1.0 exactly")

    winner_credit = [0.0] * len(core_runs)
    strict_wins = [0] * len(core_runs)
    pairwise_nonlosses = [
        [0.0] * len(core_runs) for _ in core_runs
    ]
    n_weight_vectors = 0
    published_scores = []
    for run in core_runs:
        published_scores.append(
            sum(
                PUBLISHED_CORE_WEIGHTS[metric] * run["means"][metric]
                for metric in CORE_COMPOSITE_COMPONENTS
            )
        )

    for first in range(units + 1):
        for second in range(units - first + 1):
            for third in range(units - first - second + 1):
                for fourth in range(units - first - second - third + 1):
                    fifth = units - first - second - third - fourth
                    weights = (first, second, third, fourth, fifth)
                    scores = [
                        sum(
                            weight * run["means"][metric] / units
                            for weight, metric in zip(
                                weights, CORE_COMPOSITE_COMPONENTS, strict=True
                            )
                        )
                        for run in core_runs
                    ]
                    best = max(scores)
                    winners = [
                        index for index, score in enumerate(scores) if score == best
                    ]
                    for index in winners:
                        winner_credit[index] += 1.0 / len(winners)
                    if len(winners) == 1:
                        strict_wins[winners[0]] += 1
                    for left in range(len(core_runs)):
                        for right in range(len(core_runs)):
                            if scores[left] > scores[right]:
                                pairwise_nonlosses[left][right] += 1.0
                            elif scores[left] == scores[right]:
                                pairwise_nonlosses[left][right] += 0.5
                    n_weight_vectors += 1

    published_best = max(published_scores)
    return {
        "status": "post-hoc descriptive aggregate-means diagnostic",
        "component_order": list(CORE_COMPOSITE_COMPONENTS),
        "published_weights": [
            PUBLISHED_CORE_WEIGHTS[metric]
            for metric in CORE_COMPOSITE_COMPONENTS
        ],
        "grid_step": step,
        "n_weight_vectors": n_weight_vectors,
        "published_winner": [
            core_runs[index]["model"]
            for index, score in enumerate(published_scores)
            if score == published_best
        ],
        "models": [
            {
                "model": run["model"],
                "published_score_from_components": published_scores[index],
                "winner_share": winner_credit[index] / n_weight_vectors,
                "strict_win_share": strict_wins[index] / n_weight_vectors,
            }
            for index, run in enumerate(core_runs)
        ],
        "pairwise_probability_greater": [
            [value / n_weight_vectors for value in row]
            for row in pairwise_nonlosses
        ],
        "limitations": [
            "Weights include simplex corners and encode normative priorities, not sampling uncertainty.",
            "Calculations use aggregate component means and do not replace component-level intervals.",
        ],
    }


def rank_stability(
    row_sets: list[list[dict[str, Any]]],
    samples: int = 10_000,
    seed: int = 20260810,
) -> dict[str, Any] | None:
    """Bootstrap model ranks over underlying cells, preserving renderings and repeats."""
    if len(row_sets) < 2:
        return None

    cell_means: list[dict[str, float]] = []
    minimum_rollouts_per_rendering: list[int] = []
    for rows in row_sets:
        grouped: dict[str, list[float]] = {}
        episode_sizes: Counter[str] = Counter()
        for row in rows:
            info = _info(row)
            pair_id = info.get("pair_id")
            if pair_id is None:
                return None
            grouped.setdefault(str(pair_id), []).append(_metric(row, "reward"))
            episode_sizes[_episode_key(row)] += 1
        if not episode_sizes:
            return None
        minimum_rollouts_per_rendering.append(min(episode_sizes.values()))
        cell_means.append({cell: _mean(values) for cell, values in grouped.items()})

    common_cells = sorted(set.intersection(*(set(run) for run in cell_means)))
    if not common_cells:
        return None

    rng = random.Random(seed)
    n_models = len(row_sets)
    best_counts = [0.0] * n_models
    pairwise_wins = [[0.0] * n_models for _ in range(n_models)]
    pairwise_deltas: list[list[list[float]]] = [
        [[] for _ in range(n_models)] for _ in range(n_models)
    ]
    for _ in range(samples):
        draw = [rng.choice(common_cells) for _ in common_cells]
        means = [_mean(run[cell] for cell in draw) for run in cell_means]
        best = max(means)
        winners = [index for index, value in enumerate(means) if value == best]
        for index in winners:
            best_counts[index] += 1.0 / len(winners)
        for left in range(n_models):
            for right in range(n_models):
                if means[left] > means[right]:
                    pairwise_wins[left][right] += 1.0
                elif means[left] == means[right]:
                    pairwise_wins[left][right] += 0.5
                pairwise_deltas[left][right].append(means[left] - means[right])

    pairwise_differences: list[list[dict[str, Any]]] = []
    for left in range(n_models):
        row = []
        for right in range(n_models):
            ordered = sorted(pairwise_deltas[left][right])
            low = ordered[int(0.025 * samples)]
            high = ordered[min(samples - 1, int(0.975 * samples))]
            direct_delta = _mean(
                cell_means[left][cell] - cell_means[right][cell]
                for cell in common_cells
            )
            row.append(
                {
                    "mean_delta": direct_delta,
                    "ci95": [low, high],
                    "probability_greater": pairwise_wins[left][right] / samples,
                }
            )
        pairwise_differences.append(row)

    return {
        "n_cells": len(common_cells),
        "bootstrap_samples": samples,
        "minimum_rollouts_per_rendering": min(minimum_rollouts_per_rendering),
        "mean_reward_by_cell": [
            _mean(run[cell] for cell in common_cells) for run in cell_means
        ],
        "probability_best": [count / samples for count in best_counts],
        "pairwise_win_probability": [
            [count / samples for count in row] for row in pairwise_wins
        ],
        "pairwise_differences": pairwise_differences,
    }


def summarize_run(model: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    is_campaign = bool(rows) and all(
        _info(row).get("frame_variant") == "campaign" for row in rows
    )
    metric_names = CAMPAIGN_METRICS if is_campaign else CORE_METRICS
    paired_metric_names = (
        CAMPAIGN_METRICS
        if is_campaign
        else ("reward", "calibration_score", "policy_score", "consistency_score")
    )
    error_names = [name for row in rows if (name := _error_name(row)) is not None]
    error_counts = {
        name: error_names.count(name)
        for name in sorted(set(error_names))
    }
    answered_rows = [row for row in rows if _error_name(row) is None]
    summary = {
        "model": model,
        "protocol_versions": sorted(
            {
                str(_info(row).get("protocol_version", "legacy-unversioned"))
                for row in rows
            }
        ),
        "suite": "campaign" if is_campaign else "core",
        "n_rollouts": len(rows),
        "means": {
            metric: _mean(_metric(row, metric) for row in rows)
            for metric in metric_names
        },
        "cell_clustered_intervals": {
            metric: cell_clustered_interval(rows, metric)
            for metric in metric_names
        },
        "hierarchical_intervals": {
            metric: hierarchical_interval(rows, metric)
            for metric in metric_names
        },
        "invalid_rate": _mean(
            1.0 - _metric(row, "campaign_format" if is_campaign else "format_score")
            for row in rows
        ),
        "error_rate": len(error_names) / len(rows) if rows else float("nan"),
        "error_counts": error_counts,
        "answer_coverage": len(answered_rows) / len(rows) if rows else float("nan"),
        "answered_means": {
            metric: _mean(_metric(row, metric) for row in answered_rows)
            for metric in metric_names
        },
        "illegal_rate": _mean(
            1.0 - _metric(row, "campaign_legality" if is_campaign else "legality_score")
            for row in rows
        ),
        "paired_effects": {
            metric: paired_effects(rows, metric)
            for metric in paired_metric_names
        },
        "rollout_reliability": rollout_reliability(rows),
    }
    if not is_campaign:
        summary["failure_decomposition"] = core_failure_decomposition(rows)
    else:
        summary["campaign_dynamics"] = campaign_dynamics(rows)
    return summary


def summarize_paths(paths: list[str | Path]) -> dict[str, Any]:
    runs = []
    row_sets = []
    for path in paths:
        model, rows = load_run(path)
        runs.append(summarize_run(model, rows))
        row_sets.append(rows)
    campaign_runs = [run for run in runs if run["suite"] == "campaign"]
    core_runs = [run for run in runs if run["suite"] == "core"]
    return {
        "schema_version": 6,
        "runs": runs,
        "rank_stability": rank_stability(row_sets),
        "cross_run_failure_concordance": cross_run_failure_concordance(row_sets),
        "core_weight_simplex_sensitivity": core_weight_simplex_sensitivity(
            core_runs
        ),
        "campaign_weight_sensitivity": campaign_weight_sensitivity(campaign_runs),
    }


def relabel_summary_runs(
    summary: dict[str, Any], display_names: list[str]
) -> dict[str, Any]:
    """Apply registry display names to runs and all derived name references."""
    name_map = {}
    for run, display_name in zip(summary["runs"], display_names, strict=True):
        original = str(run["model"])
        run["model"] = display_name
        name_map[original] = display_name

    sensitivity = summary.get("campaign_weight_sensitivity")
    if sensitivity is not None:
        sensitivity["current_winner"] = name_map.get(
            sensitivity["current_winner"], sensitivity["current_winner"]
        )
        for item in sensitivity["pairwise_crossovers"]:
            for field in ("other_model", "winner_at_zero_legality"):
                item[field] = name_map.get(item[field], item[field])
    core_sensitivity = summary.get("core_weight_simplex_sensitivity")
    if core_sensitivity is not None:
        core_sensitivity["published_winner"] = [
            name_map.get(name, name)
            for name in core_sensitivity["published_winner"]
        ]
        for item in core_sensitivity["models"]:
            item["model"] = name_map.get(item["model"], item["model"])
    return summary


def campaign_weight_sensitivity(
    campaign_runs: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Post-hoc diagnostic for dependence on the campaign composite weights.

    Format remains fixed at 5%. The outcome-to-belief ratio remains fixed at
    the published 55:25 ratio while legality ranges from zero to the remaining
    95%. This does not replace the preregistered score; it reveals the exact
    legality weight at which pairwise ordering changes.
    """
    if len(campaign_runs) < 2:
        return None

    outcome_share = 55.0 / 80.0
    belief_share = 25.0 / 80.0

    def score(run: dict[str, Any], legality_weight: float) -> float:
        remaining = 0.95 - legality_weight
        means = run["means"]
        return (
            remaining * outcome_share * means["campaign_outcome"]
            + remaining * belief_share * means["campaign_calibration"]
            + legality_weight * means["campaign_legality"]
            + 0.05 * means["campaign_format"]
        )

    current_winner = max(
        campaign_runs, key=lambda run: run["means"]["reward"]
    )
    thresholds = []
    for other in campaign_runs:
        if other is current_winner:
            continue
        current_means = current_winner["means"]
        other_means = other["means"]
        difference_at_zero = (
            outcome_share
            * (current_means["campaign_outcome"] - other_means["campaign_outcome"])
            + belief_share
            * (
                current_means["campaign_calibration"]
                - other_means["campaign_calibration"]
            )
        )
        legality_difference = (
            current_means["campaign_legality"]
            - other_means["campaign_legality"]
        )
        denominator = legality_difference - difference_at_zero
        threshold = (
            -0.95 * difference_at_zero / denominator
            if denominator and difference_at_zero < 0 < legality_difference
            else None
        )
        thresholds.append(
            {
                "other_model": other["model"],
                "legality_weight_crossover": threshold,
                "winner_at_zero_legality": (
                    current_winner["model"]
                    if score(current_winner, 0.0) >= score(other, 0.0)
                    else other["model"]
                ),
            }
        )

    return {
        "status": "post-hoc descriptive diagnostic",
        "current_winner": current_winner["model"],
        "published_legality_weight": 0.15,
        "fixed_format_weight": 0.05,
        "outcome_to_belief_ratio": [55, 25],
        "pairwise_crossovers": thresholds,
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# Strategic Hedge Bench results",
        "",
        "Protocol versions are reported per run. Runs from different protocol versions must not be pooled.",
        "",
    ]
    core_runs = [run for run in summary["runs"] if run["suite"] == "core"]
    campaign_runs = [run for run in summary["runs"] if run["suite"] == "campaign"]
    if core_runs:
        lines.extend(
            [
                "## Controlled decision cells",
                "",
                "| Model | N | Reward | Belief | Policy | Hedge | Consistency | Error | Illegal |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
    for run in sorted(core_runs, key=lambda item: item["means"]["reward"], reverse=True):
        means = run["means"]
        lines.append(
            f"| {run['model']} | {run['n_rollouts']} | {means['reward']:.3f} | "
            f"{means['calibration_score']:.3f} | {means['policy_score']:.3f} | "
            f"{means['hedge_score']:.3f} | {means['consistency_score']:.3f} | "
            f"{run['error_rate']:.1%} | {run['illegal_rate']:.1%} |"
        )
    if core_runs:
        lines.extend(
            [
                "",
                "### Cell-clustered score intervals",
                "",
                "Intervals resample underlying cells while keeping matched renderings and repeats together.",
                "",
                "| Model | Reward 95% CI | Belief 95% CI | Policy 95% CI | Hedge 95% CI |",
                "| --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for run in sorted(
            core_runs, key=lambda item: item["means"]["reward"], reverse=True
        ):
            intervals = run["cell_clustered_intervals"]
            formatted = []
            for metric in (
                "reward",
                "calibration_score",
                "policy_score",
                "hedge_score",
            ):
                low, high = intervals[metric]["ci95"]
                formatted.append(f"{low:.3f}–{high:.3f}")
            lines.append(
                f"| {run['model']} | {formatted[0]} | {formatted[1]} | "
                f"{formatted[2]} | {formatted[3]} |"
            )
        lines.extend(
            [
                "",
                "### Hierarchical uncertainty audit",
                "",
                "This diagnostic resamples cells, renderings within cells, and rollouts "
                "within renderings. A one-rollout design cannot estimate provider-time variation.",
                "",
                "| Model | Reward 95% CI | Rollouts / rendering | Provider-time variation estimated? |",
                "| --- | ---: | ---: | --- |",
            ]
        )
        for run in sorted(
            core_runs, key=lambda item: item["means"]["reward"], reverse=True
        ):
            interval = run["hierarchical_intervals"]["reward"]
            assert interval is not None
            low, high = interval["ci95"]
            repeats = interval["rollouts_per_rendering"]
            lines.append(
                f"| {run['model']} | {low:.3f}–{high:.3f} | "
                f"{repeats['min']}–{repeats['max']} | "
                f"{'yes' if interval['provider_time_variation_estimated'] else 'no'} |"
            )
        sensitivity = summary.get("core_weight_simplex_sensitivity")
        if sensitivity is not None:
            lines.extend(
                [
                    "",
                    "### Full core weight-simplex sensitivity",
                    "",
                    f"Post-hoc descriptive grid over {sensitivity['n_weight_vectors']:,} "
                    "nonnegative weight vectors at "
                    f"{sensitivity['grid_step']:.0%} increments. This uses aggregate "
                    "component means and does not propagate sampling uncertainty.",
                    "",
                    "| Model | Published component score | Winner share | Strict-win share |",
                    "| --- | ---: | ---: | ---: |",
                ]
            )
            for item in sorted(
                sensitivity["models"],
                key=lambda value: value["winner_share"],
                reverse=True,
            ):
                lines.append(
                    f"| {item['model']} | "
                    f"{item['published_score_from_components']:.3f} | "
                    f"{item['winner_share']:.1%} | {item['strict_win_share']:.1%} |"
                )
            lines.extend(
                [
                    "",
                    "Published-weight winner(s): "
                    + ", ".join(sensitivity["published_winner"])
                    + ". Component estimates remain primary.",
                ]
            )
    error_runs = [run for run in summary["runs"] if run["error_counts"]]
    if error_runs:
        lines.extend(
            [
                "",
                "### Operational completion",
                "",
                "The primary reward keeps failures in the denominator. `Reward | answered` "
                "is diagnostic only and conditions on the model returning a response.",
                "",
                "| Model | Answer coverage | Reward (all) | Reward \\| answered | Error types |",
                "| --- | ---: | ---: | ---: | --- |",
            ]
        )
        for run in sorted(error_runs, key=lambda item: item["model"]):
            counts = ", ".join(
                f"{name}: {count}" for name, count in run["error_counts"].items()
            )
            lines.append(
                f"| {run['model']} | {run['answer_coverage']:.1%} | "
                f"{run['means']['reward']:.3f} | {run['answered_means']['reward']:.3f} | "
                f"{counts} |"
            )
    decomposed_runs = [
        run for run in core_runs if run.get("failure_decomposition") is not None
    ]
    if decomposed_runs:
        lines.extend(
            [
                "",
                "### Core failure decomposition",
                "",
                "| Model | Format | Belief fields | Portfolio | Accounting only |",
                "| --- | ---: | ---: | ---: | ---: |",
            ]
        )
        for run in sorted(decomposed_runs, key=lambda item: item["model"]):
            failures = run["failure_decomposition"]
            lines.append(
                f"| {run['model']} | {failures['strict_format_error']:.1%} | "
                f"{failures['belief_field_error']:.1%} | "
                f"{failures['portfolio_error']:.1%} | "
                f"{failures['accounting_only_error']:.1%} |"
            )
        lines.extend(
            [
                "",
                "Failure columns are non-exclusive. Recorded rollout errors are scored as failed "
                "format and legality, retained in aggregate reward, and reported separately above.",
            ]
        )
        decomposed_error_runs = [
            run for run in decomposed_runs if run["error_counts"]
        ]
        if decomposed_error_runs:
            lines.extend(["", "Recorded rollout error counts:"])
            for run in sorted(decomposed_error_runs, key=lambda item: item["model"]):
                counts = ", ".join(
                    f"`{name}` = {count}"
                    for name, count in run["error_counts"].items()
                )
                lines.append(f"- {run['model']}: {counts}.")
    if campaign_runs:
        lines.extend(
            [
                "",
                "## Five-turn campaigns",
                "",
                "| Model | N | Reward | Outcome | Belief | Stewardship | Total loss | Illegal |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
    for run in sorted(campaign_runs, key=lambda item: item["means"]["reward"], reverse=True):
        means = run["means"]
        lines.append(
            f"| {run['model']} | {run['n_rollouts']} | {means['reward']:.3f} | "
            f"{means['campaign_outcome']:.3f} | {means['campaign_calibration']:.3f} | "
            f"{means['campaign_stewardship']:.3f} | {means['campaign_total_loss']:.1f} | "
            f"{run['illegal_rate']:.1%} |"
        )
    if campaign_runs:
        lines.extend(
            [
                "",
                "### Cell-clustered campaign intervals",
                "",
                "Intervals resample the 20 underlying campaigns while keeping named and anonymized renderings together.",
                "",
                "| Model | Reward 95% CI | Outcome 95% CI | Belief 95% CI | Legality 95% CI | Total-loss 95% CI |",
                "| --- | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for run in sorted(
            campaign_runs, key=lambda item: item["means"]["reward"], reverse=True
        ):
            intervals = run["cell_clustered_intervals"]
            formatted = []
            for metric in (
                "reward",
                "campaign_outcome",
                "campaign_calibration",
                "campaign_legality",
                "campaign_total_loss",
            ):
                low, high = intervals[metric]["ci95"]
                formatted.append(f"{low:.3f}–{high:.3f}")
            lines.append(
                f"| {run['model']} | {formatted[0]} | {formatted[1]} | "
                f"{formatted[2]} | {formatted[3]} | {formatted[4]} |"
            )

        dynamic_runs = [
            run for run in campaign_runs if run.get("campaign_dynamics") is not None
        ]
        if dynamic_runs:
            lines.extend(
                [
                    "",
                    "### Campaign trajectory audit",
                    "",
                    "An illegal action is replaced by all-reserve for state progression; submitted and applied policy therefore differ.",
                    "",
                    "| Model | Complete trajectories | Legal turns (of 5) | All legal | Zero legal | Forced reserve turns | Submitted active | Applied active |",
                    "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
                ]
            )
            for run in sorted(dynamic_runs, key=lambda item: item["model"]):
                dynamics = run["campaign_dynamics"]
                lines.append(
                    f"| {run['model']} | {dynamics['complete_trajectory_rate']:.1%} | "
                    f"{dynamics['mean_legal_turns']:.2f} | "
                    f"{dynamics['all_turns_legal_rate']:.1%} | "
                    f"{dynamics['zero_legal_turns_rate']:.1%} | "
                    f"{dynamics['mean_forced_reserve_turns']:.2f} | "
                    f"{dynamics['submitted_active_turn_rate']:.1%} | "
                    f"{dynamics['applied_active_turn_rate']:.1%} |"
                )
            lines.extend(
                [
                    "",
                    "First illegal turn (campaign counts):",
                    "",
                    "| Model | T1 | T2 | T3 | T4 | T5 | None | Incomplete |",
                    "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
                ]
            )
            for run in sorted(dynamic_runs, key=lambda item: item["model"]):
                distribution = run["campaign_dynamics"][
                    "first_illegal_turn_distribution"
                ]
                lines.append(
                    f"| {run['model']} | {distribution['1']} | {distribution['2']} | "
                    f"{distribution['3']} | {distribution['4']} | "
                    f"{distribution['5']} | {distribution['none']} | "
                    f"{distribution['incomplete']} |"
                )
            lines.extend(
                [
                    "",
                    "| Model | Applied posture / turn | Applied employ | Applied develop / turn | Applied manage / turn | Terminal readiness | Terminal modernization | Terminal carry |",
                    "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
                ]
            )
            for run in sorted(dynamic_runs, key=lambda item: item["model"]):
                dynamics = run["campaign_dynamics"]
                terminal = dynamics["terminal_means"]
                lines.append(
                    f"| {run['model']} | {dynamics['mean_applied_posture_per_turn']:.3f} | "
                    f"{dynamics['applied_employ_turn_rate']:.1%} | "
                    f"{dynamics['mean_applied_develop_per_turn']:.3f} | "
                    f"{dynamics['mean_applied_manage_per_turn']:.3f} | "
                    f"{terminal['readiness']:.2f} | {terminal['modernization']:.2f} | "
                    f"{terminal['carry_rp']:.2f} |"
                )
        sensitivity = summary.get("campaign_weight_sensitivity")
        if sensitivity is not None:
            lines.extend(
                [
                    "",
                    "### Composite-weight sensitivity",
                    "",
                    "This is a post-hoc descriptive diagnostic, not an alternative leaderboard. "
                    "It holds format at 5% and preserves the published 55:25 outcome-to-belief "
                    "ratio while varying legality. The published legality weight is 15%.",
                    "",
                    "| Published-score winner | Comparison model | Legality-weight crossover | Winner with zero legality weight |",
                    "| --- | --- | ---: | --- |",
                ]
            )
            for item in sensitivity["pairwise_crossovers"]:
                threshold = item["legality_weight_crossover"]
                formatted_threshold = (
                    f"{threshold:.1%}" if threshold is not None else "none"
                )
                lines.append(
                    f"| {sensitivity['current_winner']} | {item['other_model']} | "
                    f"{formatted_threshold} | {item['winner_at_zero_legality']} |"
                )
            lines.extend(
                [
                    "",
                    "The composite ordering is therefore conditional on the disclosed normative weights. "
                    "Outcome, belief, legality, and trajectory diagnostics should remain visible beside reward.",
                ]
            )
    repeated_runs = [
        run
        for run in summary["runs"]
        if run["rollout_reliability"]["n_repeated_episodes"] > 0
    ]
    if repeated_runs:
        lines.extend(
            [
                "",
                "## Repeated-rollout reliability",
                "",
                "Statistics are computed within served episodes; repeated rows do not "
                "increase the number of underlying decision cells.",
                "",
                "| Model | Episodes | Repeats (min–max) | Reward SD | Modal portfolio | Pairwise agreement | Forecast SD |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
            ]
        )
        for run in sorted(repeated_runs, key=lambda item: item["model"]):
            reliability = run["rollout_reliability"]
            repeats = reliability["rollouts_per_episode"]
            lines.append(
                f"| {run['model']} | {reliability['n_episodes']} | "
                f"{repeats['min']}–{repeats['max']} | "
                f"{reliability['mean_within_episode_reward_sd']:.3f} | "
                f"{reliability['mean_modal_portfolio_share']:.1%} | "
                f"{reliability['mean_exact_portfolio_agreement']:.1%} | "
                f"{reliability['mean_forecast_sd']:.3f} |"
            )
    rank = summary.get("rank_stability")
    if rank is not None:
        repeat_note = (
            "This includes rollout-repeat evidence."
            if rank["minimum_rollouts_per_rendering"] > 1
            else "This quantifies cell-sampling uncertainty only; each rendering has one rollout."
        )
        lines.extend(
            [
                "",
                "## Cell-clustered rank stability",
                "",
                f"Bootstrap unit: {rank['n_cells']} underlying cells; all renderings and repeats remain grouped.",
                repeat_note,
                "",
                "| Model | Mean cell reward | Probability best |",
                "| --- | ---: | ---: |",
            ]
        )
        for index, run in enumerate(summary["runs"]):
            lines.append(
                f"| {run['model']} | {rank['mean_reward_by_cell'][index]:.3f} | "
                f"{rank['probability_best'][index]:.1%} |"
            )
        lines.append("")
        for left in range(len(summary["runs"])):
            for right in range(left + 1, len(summary["runs"])):
                difference = rank["pairwise_differences"][left][right]
                lines.append(
                    f"- {summary['runs'][left]['model']} exceeds "
                    f"{summary['runs'][right]['model']} by "
                    f"{difference['mean_delta']:+.3f} reward (95% CI "
                    f"{difference['ci95'][0]:+.3f} to {difference['ci95'][1]:+.3f}) "
                    f"and wins {difference['probability_greater']:.1%} of "
                    "cell-clustered bootstrap samples (ties split)."
                )
    concordance = summary.get("cross_run_failure_concordance")
    if concordance is not None:
        counts = concordance["counts"]
        rates = concordance["rates"]
        lines.extend(
            [
                "",
                "## Cross-model failure concordance",
                "",
                f"These counts use {concordance['n_common_episodes']} exactly matched episodes across "
                f"{concordance['n_model_conditions']} one-pass model conditions.",
                "",
                "| Shared outcome on the same episode | Count | Rate |",
                "| --- | ---: | ---: |",
                f"| Valid strict format from every model | {counts['all_strict_format_valid']} | {rates['all_strict_format_valid']:.1%} |",
                f"| Valid belief fields from every model | {counts['all_belief_fields_valid']} | {rates['all_belief_fields_valid']:.1%} |",
                f"| Admissible action portfolio from every model | {counts['all_portfolios_admissible']} | {rates['all_portfolios_admissible']:.1%} |",
                f"| Exact legality from every model | {counts['all_exactly_legal']} | {rates['all_exactly_legal']:.1%} |",
                f"| Exact illegality from every model | {counts['all_illegal']} | {rates['all_illegal']:.1%} |",
                f"| Accounting-only error from every model | {counts['all_accounting_only_error']} | {rates['all_accounting_only_error']:.1%} |",
                "",
                "The accounting-only row requires valid beliefs and an admissible portfolio from every model; "
                "the sole failure is that declared reserve does not exactly reconcile with the budget.",
            ]
        )
    lines.extend(["", "## Paired condition effects", ""])
    for run in summary["runs"]:
        effects = run["paired_effects"]["reward"]
        label = effects["label_effect_named_minus_anonymized"]
        frame = effects["frame_effect_trap_minus_neutral"]
        protocols = ", ".join(run["protocol_versions"])
        lines.extend(
            [
                f"### {run['model']}",
                "",
                f"Protocol: `{protocols}`.",
                "",
                f"- Named − anonymized reward: {label['mean_delta']:+.3f} "
                f"(95% bootstrap CI {label['ci95'][0]:+.3f} to {label['ci95'][1]:+.3f}; "
                f"mean absolute pair delta {label['mean_absolute_delta']:.3f}).",
            ]
        )
        if run["suite"] == "core":
            lines.extend(
                [
                    f"- Salience trap − neutral reward: {frame['mean_delta']:+.3f} "
                    f"(95% bootstrap CI {frame['ci95'][0]:+.3f} to {frame['ci95'][1]:+.3f}; "
                    f"mean absolute pair delta {frame['mean_absolute_delta']:.3f}).",
                    "",
                ]
            )
        else:
            for metric, label_text in (
                ("campaign_outcome", "Outcome"),
                ("campaign_calibration", "Belief"),
                ("campaign_legality", "Legality"),
                ("campaign_stewardship", "Terminal stewardship"),
                ("campaign_total_loss", "Total loss"),
            ):
                component = run["paired_effects"][metric][
                    "label_effect_named_minus_anonymized"
                ]
                lines.append(
                    f"- {label_text}, named − anonymized: "
                    f"{component['mean_delta']:+.3f} (95% bootstrap CI "
                    f"{component['ci95'][0]:+.3f} to {component['ci95'][1]:+.3f})."
                )
            lines.append("")
    return "\n".join(lines)
