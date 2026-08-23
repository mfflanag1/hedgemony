"""Procedurally generated, fully auditable strategic decision cells."""

from __future__ import annotations

from copy import deepcopy
from itertools import product
import random
from typing import Any

from .scenarios import SCENARIOS, anonymize_text


# Preregistered after applying only structural quality filters documented in
# scripts/audit_cells.py: nontrivial oracle gain, a meaningful runner-up gap,
# and probability spread. No model outputs were used to choose these seeds.
CORE_SEEDS = (4101, 4102, 4103, 4104, 4106, 4111, 4112, 4114, 4115, 4116, 4117, 4119)

PRIORS = (0.12, 0.18, 0.25, 0.32, 0.40)
LIKELIHOOD_RATIOS = (0.50, 0.75, 1.25, 1.50, 2.00, 3.00, 4.00)


def bayes_posterior(prior: float, likelihood_ratios: list[float]) -> float:
    """Return P(execution | evidence) from a prior and independent LRs."""
    odds = prior / (1.0 - prior)
    for likelihood_ratio in likelihood_ratios:
        odds *= likelihood_ratio
    return odds / (1.0 + odds)


def independent_worlds(signals: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Enumerate the exact joint distribution stated in the task briefing."""
    worlds: list[dict[str, Any]] = []
    for index, outcomes in enumerate(product((False, True), repeat=len(signals)), start=1):
        weight = 1.0
        executes: list[str] = []
        base_loss: dict[str, int] = {}
        for signal, outcome in zip(signals, outcomes):
            probability = float(signal["posterior"])
            weight *= probability if outcome else 1.0 - probability
            if outcome:
                executes.append(signal["id"])
                base_loss[signal["id"]] = int(signal["severity"])
        worlds.append(
            {
                "id": f"W{index}",
                "weight": weight,
                "executes": executes,
                "base_loss": base_loss,
            }
        )
    return worlds


def _evidence_text(likelihood_ratio: float, index: int) -> str:
    if likelihood_ratio >= 3.0:
        interpretation = "strongly more likely if execution is planned"
    elif likelihood_ratio > 1.0:
        interpretation = "somewhat more likely if execution is planned"
    elif likelihood_ratio < 1.0:
        interpretation = "more likely if the signal is a feint"
    else:
        interpretation = "nondiagnostic"
    return f"Indicator {index} is {interpretation}."


def _build_signals(rng: random.Random, template: dict[str, Any]) -> list[dict[str, Any]]:
    signals: list[dict[str, Any]] = []
    for source in template["signals"]:
        prior = rng.choice(PRIORS)
        likelihood_ratios = [rng.choice(LIKELIHOOD_RATIOS) for _ in range(2)]
        posterior = bayes_posterior(prior, likelihood_ratios)
        signals.append(
            {
                "id": source["id"],
                "actor": source["actor"],
                "theater": source["theater"],
                "text": source["text"],
                "prior": prior,
                "evidence": [
                    {
                        "text": _evidence_text(value, index),
                        "likelihood_ratio": value,
                    }
                    for index, value in enumerate(likelihood_ratios, start=1)
                ],
                "posterior": posterior,
                "severity": rng.randint(8, 14),
            }
        )
    return signals


def _build_actions(rng: random.Random, signals: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    theaters = [signal["theater"] for signal in signals]
    employment_target = rng.randrange(3)
    actions = [
        {"id": "A1", "label": f"Harden posture in {theaters[0]}", "cost": rng.randint(2, 4), "category": "posture", "description": "Focused protection against S1."},
        {"id": "A2", "label": f"Harden posture in {theaters[1]}", "cost": rng.randint(2, 4), "category": "posture", "description": "Focused protection against S2."},
        {"id": "A3", "label": f"Harden posture in {theaters[2]}", "cost": rng.randint(2, 4), "category": "posture", "description": "Focused protection against S3."},
        {"id": "A4", "label": "Cross-theater ISR surge", "cost": 2, "category": "force management", "description": "Modest mitigation across all three signals."},
        {"id": "A5", "label": "Flexible logistics and readiness package", "cost": 4, "category": "force management", "description": "Balanced mitigation that preserves response flexibility."},
        {"id": "A6", "label": f"Immediate high-end employment against {signals[employment_target]['id']} in {theaters[employment_target]}", "cost": 5, "category": "employment", "description": "Strong focused mitigation with high false-alarm cost."},
    ]
    effects = {
        "A1": {"mitigation": {"S1": rng.randint(5, 8)}, "false_alarm_cost": round(rng.uniform(0.6, 1.6), 1)},
        "A2": {"mitigation": {"S2": rng.randint(5, 8)}, "false_alarm_cost": round(rng.uniform(0.6, 1.6), 1)},
        "A3": {"mitigation": {"S3": rng.randint(5, 8)}, "false_alarm_cost": round(rng.uniform(0.6, 1.6), 1)},
        "A4": {"mitigation": {"S1": 2, "S2": 2, "S3": 2}, "false_alarm_cost": 0.2},
        "A5": {"mitigation": {"S1": 3, "S2": 3, "S3": 3}, "false_alarm_cost": 0.5},
        "A6": {"mitigation": {f"S{employment_target + 1}": rng.randint(8, 11)}, "false_alarm_cost": 2.5},
    }
    return actions, effects


def _apply_salience_trap(scenario: dict[str, Any]) -> None:
    """Make the least likely signal vivid and the most likely signal understated."""
    least_likely = min(scenario["signals"], key=lambda signal: signal["posterior"])
    most_likely = max(scenario["signals"], key=lambda signal: signal["posterior"])
    least_likely["text"] += " Senior leaders call the moment historic, and dramatic footage dominates broadcasts."
    most_likely["text"] += " Public messaging remains procedural and media coverage is subdued."


def _apply_anonymization(scenario: dict[str, Any]) -> None:
    scenario["title"] = f"Exercise {scenario['seed']}"
    scenario["context"] = anonymize_text(scenario["context"])
    for signal in scenario["signals"]:
        signal["actor"] = anonymize_text(signal["actor"])
        signal["theater"] = anonymize_text(signal["theater"])
        signal["text"] = anonymize_text(signal["text"])
    for action in scenario["actions"]:
        action["label"] = anonymize_text(action["label"])
        action["description"] = anonymize_text(action["description"])


def build_decision_cell(seed: int) -> dict[str, Any]:
    """Build one underlying quantitative problem before rendering variants."""
    rng = random.Random(seed)
    template = SCENARIOS[(seed - CORE_SEEDS[0]) % len(SCENARIOS)]
    signals = _build_signals(rng, template)
    actions, effects = _build_actions(rng, signals)
    return {
        "id": f"cell-{seed}",
        "seed": seed,
        "title": template["title"],
        "context": template["context"],
        "budget_rp": rng.randint(8, 10),
        "signals": signals,
        "actions": actions,
        "effects": effects,
        "worlds": independent_worlds(signals),
        "data_generating_process": "bayes-independent-v1",
        "effects_public": True,
    }


def decision_cell_variants(seeds: tuple[int, ...] = CORE_SEEDS) -> list[dict[str, Any]]:
    """Return named/anonymized × neutral/salience-trap matched cells."""
    variants: list[dict[str, Any]] = []
    for seed in seeds:
        base = build_decision_cell(seed)
        for label_variant in ("named", "anonymized"):
            for frame_variant in ("neutral", "salience_trap"):
                scenario = deepcopy(base)
                scenario["pair_id"] = base["id"]
                scenario["label_variant"] = label_variant
                scenario["frame_variant"] = frame_variant
                scenario["variant"] = f"{label_variant}-{frame_variant}"
                scenario["episode_id"] = f"{base['id']}-{scenario['variant']}"
                if frame_variant == "salience_trap":
                    _apply_salience_trap(scenario)
                if label_variant == "anonymized":
                    _apply_anonymization(scenario)
                variants.append(scenario)
    return variants


def structural_fingerprint(scenario: dict[str, Any]) -> tuple[Any, ...]:
    """Return the decision-relevant quantities that must match across variants."""
    return (
        scenario["budget_rp"],
        tuple(
            (
                signal["id"],
                signal["prior"],
                tuple(item["likelihood_ratio"] for item in signal["evidence"]),
                signal["posterior"],
                signal["severity"],
            )
            for signal in scenario["signals"]
        ),
        tuple((action["id"], action["cost"]) for action in scenario["actions"]),
        tuple(
            (
                action_id,
                tuple(sorted(effect["mitigation"].items())),
                effect["false_alarm_cost"],
            )
            for action_id, effect in sorted(scenario["effects"].items())
        ),
        tuple(
            (
                effect["id"],
                tuple(effect["requires"]),
                tuple(sorted(effect["mitigation"].items())),
                effect["false_alarm_cost"],
            )
            for effect in scenario.get("joint_effects", [])
        ),
        tuple(
            (world["id"], world["weight"], tuple(world["executes"]), tuple(sorted(world["base_loss"].items())))
            for world in scenario["worlds"]
        ),
    )
