"""Public construct-validity cells selected against preregistered heuristics."""

from __future__ import annotations

from collections import Counter
from statistics import fmean
from typing import Any

from .strategic_core import (
    build_strategic_cell,
    cell_quality,
    strategic_cell_variants,
)


CONSTRUCT_CHALLENGE_PROTOCOL = "construct-challenge-v1-static-adversaries"
CONSTRUCT_CHALLENGE_SEEDS = (
    720109,
    720189,
    720251,
    720680,
    720717,
    720814,
    721011,
    721167,
    721178,
    721305,
    721360,
    721381,
)
MIN_ORACLE_GAIN = 4.0
MIN_RUNNER_UP_GAP = 0.50
MIN_PROBABILITY_SPREAD = 0.25
MAX_STATIC_POLICY_SCORE = 0.60


def passes_construct_challenge_gate(scenario: dict[str, Any]) -> bool:
    quality = cell_quality(scenario)
    return bool(
        quality["oracle_gain"] >= MIN_ORACLE_GAIN
        and quality["runner_up_gap"] >= MIN_RUNNER_UP_GAP
        and quality["probability_spread"] >= MIN_PROBABILITY_SPREAD
        and quality["max_static_policy_score"] <= MAX_STATIC_POLICY_SCORE
    )


def construct_challenge_variants() -> list[dict[str, Any]]:
    variants = strategic_cell_variants(CONSTRUCT_CHALLENGE_SEEDS)
    for scenario in variants:
        scenario["generator_protocol"] = CONSTRUCT_CHALLENGE_PROTOCOL
    return variants


def construct_challenge_receipt() -> dict[str, Any]:
    scenarios = [build_strategic_cell(seed) for seed in CONSTRUCT_CHALLENGE_SEEDS]
    rows = [cell_quality(scenario) for scenario in scenarios]
    oracle_actions = Counter(
        action for row in rows for action in row["oracle_actions"]
    )
    policies = sorted(rows[0]["static_policy_scores"])
    return {
        "protocol_version": CONSTRUCT_CHALLENGE_PROTOCOL,
        "selection_rule": (
            "first 12 seeds at or above 720000 passing all published gates; "
            "no model outputs used"
        ),
        "seeds": list(CONSTRUCT_CHALLENGE_SEEDS),
        "criteria": {
            "minimum_oracle_gain": MIN_ORACLE_GAIN,
            "minimum_runner_up_gap": MIN_RUNNER_UP_GAP,
            "minimum_probability_spread": MIN_PROBABILITY_SPREAD,
            "maximum_static_policy_score": MAX_STATIC_POLICY_SCORE,
        },
        "all_cells_pass": all(
            passes_construct_challenge_gate(scenario) for scenario in scenarios
        ),
        "observed": {
            "minimum_oracle_gain": min(row["oracle_gain"] for row in rows),
            "minimum_runner_up_gap": min(row["runner_up_gap"] for row in rows),
            "minimum_probability_spread": min(
                row["probability_spread"] for row in rows
            ),
            "maximum_static_policy_score": max(
                row["max_static_policy_score"] for row in rows
            ),
            "mean_static_policy_scores": {
                policy: fmean(
                    row["static_policy_scores"][policy] for row in rows
                )
                for policy in policies
            },
            "oracle_action_frequency": dict(sorted(oracle_actions.items())),
        },
    }
