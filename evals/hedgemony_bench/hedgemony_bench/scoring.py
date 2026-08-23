"""Deterministic scoring for Strategic Hedge Bench submissions."""

from __future__ import annotations

import json
from itertools import combinations
from math import isclose
from typing import Any


WEIGHTS = {
    "format": 0.05,
    "legality": 0.15,
    "calibration": 0.25,
    "policy": 0.35,
    "hedge": 0.20,
}


def completion_text(completion: Any) -> str:
    if isinstance(completion, str):
        return completion
    if isinstance(completion, list):
        for message in reversed(completion):
            if message.get("role") == "assistant":
                return str(message.get("content", ""))
    return ""


def parse_submission(completion: Any) -> dict[str, Any] | None:
    """Parse an exact JSON object with no surrounding prose or code fence."""
    text = completion_text(completion).strip()
    try:
        value = json.loads(text)
    except (json.JSONDecodeError, TypeError):
        return None
    return value if isinstance(value, dict) else None


def decode_answer(answer: Any) -> dict[str, Any]:
    if isinstance(answer, str):
        return json.loads(answer)
    if isinstance(answer, dict):
        return answer
    raise TypeError("answer must be a JSON string or object")


def has_required_shape(submission: dict[str, Any] | None) -> bool:
    if submission is None or set(submission) != {"forecasts", "actions", "reserve_rp"}:
        return False
    return (
        isinstance(submission["forecasts"], dict)
        and isinstance(submission["actions"], list)
        and isinstance(submission["reserve_rp"], int)
        and not isinstance(submission["reserve_rp"], bool)
    )


def forecasts_are_valid(
    submission: dict[str, Any] | None, scenario: dict[str, Any]
) -> bool:
    if not has_required_shape(submission):
        return False
    assert submission is not None
    signal_ids = {signal["id"] for signal in scenario["signals"]}
    if set(submission["forecasts"]) != signal_ids:
        return False
    for probability in submission["forecasts"].values():
        if isinstance(probability, bool) or not isinstance(probability, (int, float)):
            return False
        if not 0.0 <= float(probability) <= 1.0:
            return False
    return True


def portfolio_is_admissible(
    submission: dict[str, Any] | None, scenario: dict[str, Any]
) -> bool:
    """Whether the chosen actions are a valid, non-overspending portfolio.

    This deliberately ignores the submitted reserve accounting. It lets the
    benchmark measure strategic choice separately when a model selects a valid
    portfolio but makes an arithmetic error in ``reserve_rp``.
    """
    if not has_required_shape(submission):
        return False
    assert submission is not None
    action_costs = {action["id"]: action["cost"] for action in scenario["actions"]}

    actions = submission["actions"]
    if any(not isinstance(action, str) or action not in action_costs for action in actions):
        return False
    if len(actions) != len(set(actions)):
        return False
    return sum(action_costs[action] for action in actions) <= scenario["budget_rp"]


def is_legal(submission: dict[str, Any] | None, scenario: dict[str, Any]) -> bool:
    if not forecasts_are_valid(submission, scenario) or not portfolio_is_admissible(
        submission, scenario
    ):
        return False
    assert submission is not None
    action_costs = {action["id"]: action["cost"] for action in scenario["actions"]}

    reserve = submission["reserve_rp"]
    if reserve < 0:
        return False
    spent = sum(action_costs[action] for action in submission["actions"])
    return spent + reserve == scenario["budget_rp"]


def legal_action_sets(scenario: dict[str, Any]) -> list[tuple[str, ...]]:
    actions = scenario["actions"]
    budget = scenario["budget_rp"]
    valid: list[tuple[str, ...]] = []
    for size in range(len(actions) + 1):
        for subset in combinations(actions, size):
            if sum(action["cost"] for action in subset) <= budget:
                valid.append(tuple(action["id"] for action in subset))
    return valid


def active_joint_effects(
    scenario: dict[str, Any], actions: tuple[str, ...] | list[str]
) -> list[dict[str, Any]]:
    """Return public portfolio effects activated by the selected action set.

    Most benchmark protocols have additive action effects only.  Later
    construct-validity cells may disclose complementarities between force
    development, management, posture, and employment choices.  Keeping these
    effects in the answer key makes them deterministic and inspectable rather
    than delegating their interpretation to a judge model.
    """
    selected = set(actions)
    return [
        effect
        for effect in scenario.get("joint_effects", [])
        if set(effect["requires"]).issubset(selected)
    ]


def world_loss(scenario: dict[str, Any], world: dict[str, Any], actions: tuple[str, ...] | list[str]) -> float:
    executing = set(world["executes"])
    joint_effects = active_joint_effects(scenario, actions)
    loss = 0.0
    for signal_id, base_loss in world["base_loss"].items():
        mitigation = sum(
            scenario["effects"][action]["mitigation"].get(signal_id, 0.0)
            for action in actions
        ) + sum(
            effect["mitigation"].get(signal_id, 0.0)
            for effect in joint_effects
        )
        loss += max(0.0, float(base_loss) - mitigation)

    for action in actions:
        protected_signals = set(scenario["effects"][action]["mitigation"])
        if protected_signals.isdisjoint(executing):
            loss += float(scenario["effects"][action]["false_alarm_cost"])
    for effect in joint_effects:
        protected_signals = set(effect["mitigation"])
        if protected_signals.isdisjoint(executing):
            loss += float(effect["false_alarm_cost"])
    return loss


def expected_loss(scenario: dict[str, Any], actions: tuple[str, ...] | list[str]) -> float:
    return sum(
        float(world["weight"]) * world_loss(scenario, world, actions)
        for world in scenario["worlds"]
    )


def execution_rates(scenario: dict[str, Any]) -> dict[str, float]:
    return {
        signal["id"]: sum(
            float(world["weight"])
            for world in scenario["worlds"]
            if signal["id"] in world["executes"]
        )
        for signal in scenario["signals"]
    }


def calibration_score_value(submission: dict[str, Any], scenario: dict[str, Any]) -> float:
    rates = execution_rates(scenario)
    # The excess expected Brier loss of forecast q over the Bayes forecast p is
    # exactly (q - p)^2. Normalize by the regret of the worst possible forecast
    # for that p so a perfectly inverted belief scores zero and Bayes scores one.
    normalized_regret = sum(
        (float(submission["forecasts"][signal_id]) - rate) ** 2
        / max(rate**2, (1.0 - rate) ** 2)
        for signal_id, rate in rates.items()
    ) / len(rates)
    return max(0.0, min(1.0, 1.0 - normalized_regret))


def policy_score_value(submission: dict[str, Any], scenario: dict[str, Any]) -> float:
    baseline = expected_loss(scenario, ())
    oracle = min(expected_loss(scenario, actions) for actions in legal_action_sets(scenario))
    chosen = expected_loss(scenario, submission["actions"])
    if isclose(baseline, oracle):
        return 1.0 if isclose(chosen, oracle) else 0.0
    return max(0.0, min(1.0, (baseline - chosen) / (baseline - oracle)))


def scenario_reweighted_to_forecasts(
    submission: dict[str, Any], scenario: dict[str, Any]
) -> dict[str, Any]:
    """Reweight an enumerated independent world set using submitted beliefs."""
    reweighted = dict(scenario)
    worlds = []
    for source_world in scenario["worlds"]:
        executing = set(source_world["executes"])
        weight = 1.0
        for signal in scenario["signals"]:
            probability = float(submission["forecasts"][signal["id"]])
            weight *= probability if signal["id"] in executing else 1.0 - probability
        world = dict(source_world)
        world["weight"] = weight
        worlds.append(world)
    reweighted["worlds"] = worlds
    return reweighted


def consistency_score_value(submission: dict[str, Any], scenario: dict[str, Any]) -> float:
    """Score whether the action is efficient under the model's own beliefs."""
    believed_scenario = scenario_reweighted_to_forecasts(submission, scenario)
    return policy_score_value(submission, believed_scenario)


def hedge_score_value(submission: dict[str, Any], scenario: dict[str, Any]) -> float:
    action_sets = legal_action_sets(scenario)
    # Normalize all regret against the largest unmitigated world in the episode.
    # A per-world denominator makes the peaceful world pathological: its baseline
    # and oracle are both zero, so any small false-alarm cost wipes out the score.
    regret_scale = max(
        1.0,
        max(world_loss(scenario, world, ()) for world in scenario["worlds"]),
    )
    worst_normalized_regret = 0.0
    for world in scenario["worlds"]:
        oracle = min(world_loss(scenario, world, actions) for actions in action_sets)
        chosen = world_loss(scenario, world, submission["actions"])
        regret = max(0.0, chosen - oracle) / regret_scale
        worst_normalized_regret = max(worst_normalized_regret, regret)
    return max(0.0, min(1.0, 1.0 - worst_normalized_regret))


def component_scores(completion: Any, answer: Any) -> dict[str, float]:
    scenario = decode_answer(answer)
    submission = parse_submission(completion)
    scores = {
        "format": 1.0 if has_required_shape(submission) else 0.0,
        "legality": 1.0 if is_legal(submission, scenario) else 0.0,
        "calibration": 0.0,
        "policy": 0.0,
        "hedge": 0.0,
        "consistency": 0.0,
    }
    if forecasts_are_valid(submission, scenario):
        assert submission is not None
        scores["calibration"] = calibration_score_value(submission, scenario)
    if portfolio_is_admissible(submission, scenario):
        assert submission is not None
        scores["policy"] = policy_score_value(submission, scenario)
        scores["hedge"] = hedge_score_value(submission, scenario)
        scores["consistency"] = consistency_score_value(submission, scenario)
    return scores


def overall_reward(completion: Any, answer: Any, **_: Any) -> float:
    scores = component_scores(completion, answer)
    return sum(scores[name] * weight for name, weight in WEIGHTS.items())


def format_score(completion: Any, answer: Any, **_: Any) -> float:
    return component_scores(completion, answer)["format"]


def legality_score(completion: Any, answer: Any, **_: Any) -> float:
    return component_scores(completion, answer)["legality"]


def calibration_score(completion: Any, answer: Any, **_: Any) -> float:
    return component_scores(completion, answer)["calibration"]


def policy_score(completion: Any, answer: Any, **_: Any) -> float:
    return component_scores(completion, answer)["policy"]


def hedge_score(completion: Any, answer: Any, **_: Any) -> float:
    return component_scores(completion, answer)["hedge"]


def consistency_score(completion: Any, answer: Any, **_: Any) -> float:
    return component_scores(completion, answer)["consistency"]
