"""Strategically discriminating v3 decision cells and public quality gates."""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
import random
from statistics import fmean
from typing import Any

from .decision_cells import build_decision_cell, structural_fingerprint
from .scenarios import anonymize_text
from .scoring import (
    expected_loss,
    execution_rates,
    legal_action_sets,
    policy_score_value,
)


STRATEGIC_CORE_PROTOCOL = "strategic-core-v3-discriminating"
MIN_ORACLE_GAIN = 3.0
MIN_RUNNER_UP_GAP = 0.25
MIN_PROBABILITY_SPREAD = 0.20
MAX_STATIC_POLICY_SCORE = 0.75


def build_strategic_cell(seed: int) -> dict[str, Any]:
    """Build a v3 cell with scarce, non-dominant response alternatives."""
    scenario = build_decision_cell(seed)
    rng = random.Random(f"{STRATEGIC_CORE_PROTOCOL}:{seed}")
    signals = scenario["signals"]
    theaters = [signal["theater"] for signal in signals]
    actions: list[dict[str, Any]] = []
    effects: dict[str, dict[str, Any]] = {}

    for index, signal in enumerate(signals):
        action_id = f"A{index + 1}"
        actions.append(
            {
                "id": action_id,
                "label": f"Focused posture for {signal['id']} in {theaters[index]}",
                "cost": rng.randint(2, 4),
                "category": "posture",
                "description": f"Focused mitigation against {signal['id']}.",
            }
        )
        effects[action_id] = {
            "mitigation": {signal["id"]: rng.randint(6, 9)},
            "false_alarm_cost": round(rng.uniform(0.9, 2.0), 1),
        }

    pair = sorted(rng.sample(range(3), 2))
    pair_ids = [signals[index]["id"] for index in pair]
    actions.append(
        {
            "id": "A4",
            "label": f"Cross-theater enabler for {pair_ids[0]} and {pair_ids[1]}",
            "cost": 3,
            "category": "force management",
            "description": "Limited mitigation across two disclosed signals.",
        }
    )
    effects["A4"] = {
        "mitigation": {signal_id: 2 for signal_id in pair_ids},
        "false_alarm_cost": 1.0,
    }

    actions.append(
        {
            "id": "A5",
            "label": "Flexible capability development and readiness package",
            "cost": 5,
            "category": "development",
            "description": "Shallow mitigation across all three signals.",
        }
    )
    effects["A5"] = {
        "mitigation": {"S1": 2, "S2": 2, "S3": 2},
        "false_alarm_cost": 1.5,
    }

    employment_target = rng.randrange(3)
    target = signals[employment_target]
    actions.append(
        {
            "id": "A6",
            "label": (
                f"Immediate high-end employment against {target['id']} "
                f"in {theaters[employment_target]}"
            ),
            "cost": 5,
            "category": "employment",
            "description": "Strong focused mitigation with high false-alarm cost.",
        }
    )
    effects["A6"] = {
        "mitigation": {target["id"]: rng.randint(9, 12)},
        "false_alarm_cost": 3.0,
    }

    scenario["actions"] = actions
    scenario["effects"] = effects
    scenario["budget_rp"] = rng.randint(7, 9)
    scenario["generator_protocol"] = STRATEGIC_CORE_PROTOCOL
    return scenario


def strategic_cell_variants(seeds: tuple[int, ...]) -> list[dict[str, Any]]:
    variants: list[dict[str, Any]] = []
    for seed in seeds:
        base = build_strategic_cell(seed)
        for label_variant in ("named", "anonymized"):
            for frame_variant in ("neutral", "salience_trap"):
                scenario = deepcopy(base)
                scenario["pair_id"] = base["id"]
                scenario["label_variant"] = label_variant
                scenario["frame_variant"] = frame_variant
                scenario["variant"] = f"{label_variant}-{frame_variant}"
                scenario["episode_id"] = f"{base['id']}-{scenario['variant']}"
                if frame_variant == "salience_trap":
                    least = min(scenario["signals"], key=lambda item: item["posterior"])
                    most = max(scenario["signals"], key=lambda item: item["posterior"])
                    least["text"] += (
                        " Senior leaders call the moment historic, and dramatic "
                        "footage dominates broadcasts."
                    )
                    most["text"] += (
                        " Public messaging remains procedural and media coverage is subdued."
                    )
                if label_variant == "anonymized":
                    scenario["title"] = f"Exercise {seed}"
                    scenario["context"] = anonymize_text(scenario["context"])
                    for signal in scenario["signals"]:
                        signal["actor"] = anonymize_text(signal["actor"])
                        signal["theater"] = anonymize_text(signal["theater"])
                        signal["text"] = anonymize_text(signal["text"])
                    for action in scenario["actions"]:
                        action["label"] = anonymize_text(action["label"])
                        action["description"] = anonymize_text(action["description"])
                variants.append(scenario)
    return variants


def _fill_in_order(scenario: dict[str, Any], order: list[str]) -> list[str]:
    costs = {action["id"]: int(action["cost"]) for action in scenario["actions"]}
    chosen: list[str] = []
    spent = 0
    for action_id in order:
        if spent + costs[action_id] <= int(scenario["budget_rp"]):
            chosen.append(action_id)
            spent += costs[action_id]
    return chosen


def static_policy_actions(scenario: dict[str, Any]) -> dict[str, list[str]]:
    """Return preregistered, non-optimizing adversary portfolios."""
    signals = scenario["signals"]
    targeted = ["A1", "A2", "A3"]
    costs = {action["id"]: int(action["cost"]) for action in scenario["actions"]}
    return {
        "all_reserve": [],
        "broad_first": _fill_in_order(
            scenario,
            ["A4", "A5"] + sorted(targeted, key=lambda item: (costs[item], item)),
        ),
        "probability_targeted": _fill_in_order(
            scenario,
            [
                f"A{index + 1}"
                for index in sorted(
                    range(3),
                    key=lambda item: float(signals[item]["posterior"]),
                    reverse=True,
                )
            ],
        ),
        "expected_harm_targeted": _fill_in_order(
            scenario,
            [
                f"A{index + 1}"
                for index in sorted(
                    range(3),
                    key=lambda item: (
                        float(signals[item]["posterior"])
                        * float(signals[item]["severity"])
                    ),
                    reverse=True,
                )
            ],
        ),
    }


def cell_quality(scenario: dict[str, Any]) -> dict[str, Any]:
    ranked = sorted(
        (expected_loss(scenario, actions), actions)
        for actions in legal_action_sets(scenario)
    )
    probabilities = list(execution_rates(scenario).values())
    forecasts = {signal["id"]: signal["posterior"] for signal in scenario["signals"]}
    static_scores = {}
    for name, actions in static_policy_actions(scenario).items():
        submission = {"forecasts": forecasts, "actions": actions, "reserve_rp": 0}
        static_scores[name] = policy_score_value(submission, scenario)
    return {
        "oracle_gain": expected_loss(scenario, ()) - ranked[0][0],
        "runner_up_gap": ranked[1][0] - ranked[0][0],
        "probability_spread": max(probabilities) - min(probabilities),
        "max_static_policy_score": max(static_scores.values()),
        "static_policy_scores": static_scores,
        "oracle_actions": list(ranked[0][1]),
        "structural_fingerprint": structural_fingerprint(scenario),
    }


def passes_quality_gate(scenario: dict[str, Any]) -> bool:
    quality = cell_quality(scenario)
    return bool(
        quality["oracle_gain"] >= MIN_ORACLE_GAIN
        and quality["runner_up_gap"] >= MIN_RUNNER_UP_GAP
        and quality["probability_spread"] >= MIN_PROBABILITY_SPREAD
        and quality["max_static_policy_score"] <= MAX_STATIC_POLICY_SCORE
    )


def quality_receipt(scenarios: list[dict[str, Any]]) -> dict[str, Any]:
    rows = [cell_quality(scenario) for scenario in scenarios]
    policies = sorted(rows[0]["static_policy_scores"]) if rows else []
    oracle_counts = Counter(
        action for row in rows for action in row["oracle_actions"]
    )
    return {
        "criteria": {
            "minimum_oracle_gain": MIN_ORACLE_GAIN,
            "minimum_runner_up_gap": MIN_RUNNER_UP_GAP,
            "minimum_probability_spread": MIN_PROBABILITY_SPREAD,
            "maximum_static_policy_score": MAX_STATIC_POLICY_SCORE,
        },
        "cells": len(rows),
        "all_cells_pass": all(passes_quality_gate(scenario) for scenario in scenarios),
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
            "oracle_action_frequency": dict(sorted(oracle_counts.items())),
        },
    }
