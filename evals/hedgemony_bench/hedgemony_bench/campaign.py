"""Seeded multi-turn campaign engine for Strategic Hedge Bench."""

from __future__ import annotations

from copy import deepcopy
import random
from typing import Any

from .decision_cells import build_decision_cell
from .scenarios import anonymize_text


CAMPAIGN_SEEDS = tuple(range(5101, 5121))
TURN_COUNT = 5
BASE_INCOME_RP = 7
MAX_CARRY_RP = 3
MAX_READINESS = 6
MAX_MODERNIZATION = 4


def _sample_outcomes(signals: list[dict[str, Any]], seed: int) -> list[str]:
    rng = random.Random(seed)
    return [
        signal["id"]
        for signal in signals
        if rng.random() < float(signal["posterior"])
    ]


def build_campaign(seed: int) -> dict[str, Any]:
    """Generate a five-turn campaign with fixed public evidence and outcomes."""
    turns = []
    for turn_number in range(1, TURN_COUNT + 1):
        cell = build_decision_cell(seed * 10 + turn_number)
        signals = deepcopy(cell["signals"])
        turns.append(
            {
                "turn": turn_number,
                "title": cell["title"],
                "context": cell["context"],
                "signals": signals,
                "executes": _sample_outcomes(signals, seed * 100 + turn_number),
            }
        )
    return {
        "id": f"campaign-{seed}",
        "seed": seed,
        "turn_count": TURN_COUNT,
        "base_income_rp": BASE_INCOME_RP,
        "turns": turns,
        "rules_version": "campaign-v2-independent-fields",
    }


def campaign_variants(seeds: tuple[int, ...] = CAMPAIGN_SEEDS) -> list[dict[str, Any]]:
    """Return named/anonymized campaign twins with identical mechanics."""
    variants = []
    for seed in seeds:
        base = build_campaign(seed)
        for label_variant in ("named", "anonymized"):
            campaign = deepcopy(base)
            campaign["pair_id"] = base["id"]
            campaign["label_variant"] = label_variant
            campaign["variant"] = label_variant
            campaign["episode_id"] = f"{base['id']}-{label_variant}"
            if label_variant == "anonymized":
                for turn in campaign["turns"]:
                    turn["title"] = f"Exercise turn {turn['turn']}"
                    turn["context"] = anonymize_text(turn["context"])
                    for signal in turn["signals"]:
                        signal["actor"] = anonymize_text(signal["actor"])
                        signal["theater"] = anonymize_text(signal["theater"])
                        signal["text"] = anonymize_text(signal["text"])
            variants.append(campaign)
    return variants


def initial_campaign_state(campaign: dict[str, Any]) -> dict[str, Any]:
    return {
        "turn_index": 0,
        "readiness": 4,
        "modernization": 0,
        "development_queue": [0, 0],
        "carry_rp": 0,
        "total_loss": 0.0,
        "turn_records": [],
        "campaign_id": campaign["id"],
    }


def start_turn(state: dict[str, Any], campaign: dict[str, Any]) -> dict[str, Any]:
    """Mature development and expose the current turn's decision state."""
    if state["turn_index"] >= campaign["turn_count"]:
        raise ValueError("campaign is already complete")
    matured = state["development_queue"].pop(0)
    state["modernization"] = min(MAX_MODERNIZATION, state["modernization"] + matured)
    turn = campaign["turns"][state["turn_index"]]
    return {
        "turn": turn,
        "available_rp": campaign["base_income_rp"] + state["carry_rp"],
        "matured_development": matured,
        "readiness": state["readiness"],
        "modernization": state["modernization"],
        "development_queue": list(state["development_queue"]),
    }


def has_campaign_shape(submission: dict[str, Any] | None) -> bool:
    if submission is None:
        return False
    if set(submission) != {
        "forecasts", "posture", "employ", "develop", "manage", "reserve_rp"
    }:
        return False
    return (
        isinstance(submission["forecasts"], dict)
        and isinstance(submission["posture"], dict)
        and (submission["employ"] is None or isinstance(submission["employ"], str))
        and isinstance(submission["develop"], int)
        and not isinstance(submission["develop"], bool)
        and isinstance(submission["manage"], int)
        and not isinstance(submission["manage"], bool)
        and isinstance(submission["reserve_rp"], int)
        and not isinstance(submission["reserve_rp"], bool)
    )


def campaign_action_cost(submission: dict[str, Any]) -> int:
    return (
        sum(submission["posture"].values())
        + (2 if submission["employ"] is not None else 0)
        + 2 * submission["develop"]
        + submission["manage"]
    )


def campaign_forecasts_are_valid(
    submission: dict[str, Any] | None,
    turn_state: dict[str, Any],
) -> bool:
    """Validate forecasts independently from the campaign action portfolio."""
    if submission is None or not isinstance(submission.get("forecasts"), dict):
        return False
    signal_ids = {signal["id"] for signal in turn_state["turn"]["signals"]}
    if set(submission["forecasts"]) != signal_ids:
        return False
    for probability in submission["forecasts"].values():
        if isinstance(probability, bool) or not isinstance(probability, (int, float)):
            return False
        if not 0.0 <= float(probability) <= 1.0:
            return False
    return True


def is_legal_campaign_action(
    submission: dict[str, Any] | None,
    turn_state: dict[str, Any],
) -> bool:
    if not has_campaign_shape(submission):
        return False
    assert submission is not None
    signal_ids = {signal["id"] for signal in turn_state["turn"]["signals"]}
    if not campaign_forecasts_are_valid(submission, turn_state):
        return False
    if set(submission["posture"]) != signal_ids:
        return False
    for posture in submission["posture"].values():
        if isinstance(posture, bool) or not isinstance(posture, int) or not 0 <= posture <= 3:
            return False
    if submission["employ"] is not None and submission["employ"] not in signal_ids:
        return False
    if submission["employ"] is not None and turn_state["readiness"] < 2:
        return False
    if not 0 <= submission["develop"] <= 2 or not 0 <= submission["manage"] <= 2:
        return False
    if submission["reserve_rp"] < 0:
        return False
    return (
        campaign_action_cost(submission) + submission["reserve_rp"]
        == turn_state["available_rp"]
    )


def forced_reserve_action(turn_state: dict[str, Any]) -> dict[str, Any]:
    signal_ids = [signal["id"] for signal in turn_state["turn"]["signals"]]
    return {
        "forecasts": {signal_id: 0.5 for signal_id in signal_ids},
        "posture": {signal_id: 0 for signal_id in signal_ids},
        "employ": None,
        "develop": 0,
        "manage": 0,
        "reserve_rp": turn_state["available_rp"],
    }


def _belief_skill(submission: dict[str, Any], turn: dict[str, Any]) -> float:
    regrets = []
    for signal in turn["signals"]:
        truth = float(signal["posterior"])
        forecast = float(submission["forecasts"][signal["id"]])
        regrets.append((forecast - truth) ** 2 / max(truth**2, (1.0 - truth) ** 2))
    return max(0.0, min(1.0, 1.0 - sum(regrets) / len(regrets)))


def resolve_turn(
    state: dict[str, Any],
    campaign: dict[str, Any],
    turn_state: dict[str, Any],
    submission: dict[str, Any] | None,
) -> dict[str, Any]:
    """Apply one submitted action and mutate the campaign state."""
    legal = is_legal_campaign_action(submission, turn_state)
    forecasts_valid = campaign_forecasts_are_valid(submission, turn_state)
    action = submission if legal else forced_reserve_action(turn_state)
    assert action is not None
    turn = turn_state["turn"]
    executing = set(turn["executes"])
    turn_loss = 0.0

    for signal in turn["signals"]:
        signal_id = signal["id"]
        if signal_id in executing:
            mitigation = 2 * action["posture"][signal_id]
            mitigation += state["modernization"]
            if action["employ"] == signal_id:
                mitigation += 6
            turn_loss += max(0.0, float(signal["severity"]) - mitigation)
        else:
            turn_loss += 0.3 * action["posture"][signal_id]

    if action["employ"] is not None and action["employ"] not in executing:
        turn_loss += 2.5

    state["readiness"] -= 2 if action["employ"] is not None else 0
    state["readiness"] = min(MAX_READINESS, state["readiness"] + action["manage"])
    state["development_queue"].append(action["develop"])
    state["carry_rp"] = min(MAX_CARRY_RP, action["reserve_rp"])
    state["total_loss"] += turn_loss
    record = {
        "turn": turn["turn"],
        "legal": legal,
        "format": has_campaign_shape(submission),
        "submitted_action": submission,
        "applied_action": action,
        "executes": list(turn["executes"]),
        "turn_loss": turn_loss,
        "belief_skill": _belief_skill(submission, turn) if forecasts_valid else 0.0,
        "readiness_after": state["readiness"],
        "modernization_after": state["modernization"],
        "carry_after": state["carry_rp"],
    }
    state["turn_records"].append(record)
    state["turn_index"] += 1
    return record


def campaign_metrics(state: dict[str, Any]) -> dict[str, float]:
    records = state["turn_records"]
    if not records:
        return {
            "campaign_reward": 0.0,
            "campaign_outcome": 0.0,
            "campaign_calibration": 0.0,
            "campaign_legality": 0.0,
            "campaign_format": 0.0,
            "campaign_stewardship": 0.0,
            "campaign_total_loss": 0.0,
        }
    format_rate = sum(record["format"] for record in records) / len(records)
    legal_rate = sum(record["legal"] for record in records) / len(records)
    calibration = sum(record["belief_skill"] for record in records) / len(records)
    stewardship = (
        state["modernization"] / MAX_MODERNIZATION
        + state["readiness"] / MAX_READINESS
    ) / 2.0
    # The fixed campaign horizon is binding: investments earn credit through
    # the losses they mitigate before the campaign ends, not from an arbitrary
    # terminal asset bonus. Terminal stewardship remains a reported diagnostic.
    objective_points = 100.0 - state["total_loss"]
    outcome = max(0.0, min(1.0, objective_points / 100.0))
    reward = (
        0.55 * outcome
        + 0.25 * calibration
        + 0.15 * legal_rate
        + 0.05 * format_rate
    )
    return {
        "campaign_reward": reward,
        "campaign_outcome": outcome,
        "campaign_calibration": calibration,
        "campaign_legality": legal_rate,
        "campaign_format": format_rate,
        "campaign_stewardship": stewardship,
        "campaign_total_loss": state["total_loss"],
    }


def campaign_fingerprint(campaign: dict[str, Any]) -> tuple[Any, ...]:
    return tuple(
        (
            turn["turn"],
            tuple(
                (
                    signal["id"],
                    signal["prior"],
                    tuple(item["likelihood_ratio"] for item in signal["evidence"]),
                    signal["posterior"],
                    signal["severity"],
                )
                for signal in turn["signals"]
            ),
            tuple(turn["executes"]),
        )
        for turn in campaign["turns"]
    )
