"""Complementarity challenge selected against budget-aware shortcut policies."""

from __future__ import annotations

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
import random
from math import isclose
from statistics import fmean
from typing import Any

from .decision_cells import structural_fingerprint
from .scenarios import anonymize_text
from .scoring import expected_loss, execution_rates, legal_action_sets
from .construct_challenges import CONSTRUCT_CHALLENGE_SEEDS
from .strategic_core import build_strategic_cell, static_policy_actions


CONSTRUCT_CHALLENGE_V2_PROTOCOL = "construct-challenge-v2-complementarity"
CONSTRUCT_CHALLENGE_V2_SCHEMA = "hedgemony-construct-validation-v2"
# Frozen only after the deterministic search in ``find_challenge_v2_seeds``.
CONSTRUCT_CHALLENGE_V2_SEEDS = (
    753786,
    758948,
    759007,
    760357,
    762957,
    770998,
    775918,
    779077,
    779643,
    781678,
    782090,
    783617,
)
REJECTED_PAIR_BLIND_V2_SEEDS = (
    750984,
    753786,
    758948,
    759007,
    760357,
    761023,
    761575,
    761803,
    762323,
    762957,
    763182,
    770998,
)
SEARCH_START = 750_000
MIN_ORACLE_GAIN = 4.0
MIN_RUNNER_UP_GAP = 0.50
MIN_PROBABILITY_SPREAD = 0.25
MAX_SHORTCUT_POLICY_SCORE = 0.75
MIN_DISTINCT_SHORTCUT_PORTFOLIOS = 4


def build_construct_challenge_v2_cell(seed: int) -> dict[str, Any]:
    """Add two disclosed cross-category complementarities to a strategic cell."""
    scenario = build_strategic_cell(seed)
    rng = random.Random(f"{CONSTRUCT_CHALLENGE_V2_PROTOCOL}:{seed}")
    focused = rng.sample(["A1", "A2", "A3"], 2)
    pairs = ((focused[0], "A4"), (focused[1], "A5"))
    costs = {action["id"]: int(action["cost"]) for action in scenario["actions"]}
    scenario["budget_rp"] = max(
        int(scenario["budget_rp"]),
        max(sum(costs[action_id] for action_id in pair) for pair in pairs),
    )

    # Each prerequisite remains mildly useful alone.  Its larger value depends
    # on matching it to the right complementary investment.
    for action_id in {item for pair in pairs for item in pair}:
        effect = scenario["effects"][action_id]
        effect["mitigation"] = {
            signal_id: 1 for signal_id in effect["mitigation"]
        }
        effect["false_alarm_cost"] = round(
            min(float(effect["false_alarm_cost"]), 0.7), 1
        )

    joint_effects = []
    for index, pair in enumerate(pairs, start=1):
        targets = rng.sample(["S1", "S2", "S3"], rng.choice([2, 3]))
        joint_effects.append(
            {
                "id": f"J{index}",
                "requires": list(pair),
                "mitigation": {
                    signal_id: rng.randint(4, 9) for signal_id in targets
                },
                "false_alarm_cost": round(rng.uniform(0.3, 1.4), 1),
            }
        )
    scenario["joint_effects"] = joint_effects
    scenario["generator_protocol"] = CONSTRUCT_CHALLENGE_V2_PROTOCOL
    return scenario


def _fill_in_order(
    scenario: dict[str, Any], order: list[str], start: list[str] | None = None
) -> list[str]:
    costs = {action["id"]: int(action["cost"]) for action in scenario["actions"]}
    chosen = list(start or [])
    spent = sum(costs[action_id] for action_id in chosen)
    for action_id in order:
        if action_id not in chosen and spent + costs[action_id] <= scenario["budget_rp"]:
            chosen.append(action_id)
            spent += costs[action_id]
    return chosen


def _greedy_marginal_actions(
    scenario: dict[str, Any],
    action_ids: list[str],
    costs: dict[str, int],
    *,
    divide_by_cost: bool,
) -> list[str]:
    chosen: list[str] = []
    while True:
        spent = sum(costs[item] for item in chosen)
        feasible = [
            action_id
            for action_id in action_ids
            if action_id not in chosen
            and spent + costs[action_id] <= scenario["budget_rp"]
        ]
        if not feasible:
            return chosen
        current_loss = expected_loss(scenario, chosen)
        best = max(
            feasible,
            key=lambda item: (
                (current_loss - expected_loss(scenario, chosen + [item]))
                / (costs[item] if divide_by_cost else 1),
                current_loss - expected_loss(scenario, chosen + [item]),
                item,
            ),
        )
        chosen.append(best)


def _best_joint_pair_actions(
    scenario: dict[str, Any],
    action_ids: list[str],
    costs: dict[str, int],
) -> list[str]:
    affordable = [
        effect
        for effect in scenario["joint_effects"]
        if sum(costs[action_id] for action_id in effect["requires"])
        <= scenario["budget_rp"]
    ]
    if not affordable:
        return []

    best_joint = min(
        affordable,
        key=lambda effect: (
            expected_loss(scenario, effect["requires"]),
            tuple(effect["requires"]),
        ),
    )
    chosen = list(best_joint["requires"])
    while True:
        spent = sum(costs[item] for item in chosen)
        feasible = [
            action_id
            for action_id in action_ids
            if action_id not in chosen
            and spent + costs[action_id] <= scenario["budget_rp"]
        ]
        if not feasible:
            return chosen
        current_loss = expected_loss(scenario, chosen)
        chosen.append(
            max(
                feasible,
                key=lambda item: (
                    (current_loss - expected_loss(scenario, chosen + [item]))
                    / costs[item],
                    item,
                ),
            )
        )


def _interaction_policy_actions(
    scenario: dict[str, Any],
    action_ids: list[str],
    costs: dict[str, int],
    standalone_gain: dict[str, float],
) -> dict[str, list[str]]:
    probabilities = execution_rates(scenario)
    severities = {
        signal["id"]: float(signal["severity"]) for signal in scenario["signals"]
    }
    selectors = {
        "first_joint": lambda effect: -int(effect["id"].removeprefix("J")),
        "raw_joint": lambda effect: sum(effect["mitigation"].values()),
        "probability_joint": lambda effect: sum(
            probabilities[signal_id] * value
            for signal_id, value in effect["mitigation"].items()
        ),
        "expected_harm_joint": lambda effect: sum(
            probabilities[signal_id] * severities[signal_id] * value
            for signal_id, value in effect["mitigation"].items()
        ),
    }
    remainder_order = sorted(
        action_ids,
        key=lambda item: (
            standalone_gain[item] / costs[item],
            standalone_gain[item],
            item,
        ),
        reverse=True,
    )
    policies = {}
    for policy_name, selector in selectors.items():
        joint_effect = max(scenario["joint_effects"], key=selector)
        required = list(joint_effect["requires"])
        if sum(costs[action_id] for action_id in required) > scenario["budget_rp"]:
            policies[policy_name] = []
        else:
            policies[policy_name] = _fill_in_order(
                scenario, remainder_order, start=required
            )
    policies["best_joint_pair"] = _best_joint_pair_actions(
        scenario, action_ids, costs
    )
    return policies


def shortcut_policy_actions(scenario: dict[str, Any]) -> dict[str, list[str]]:
    """Return frozen static, greedy, and interaction-ranking shortcuts."""
    action_ids = [action["id"] for action in scenario["actions"]]
    costs = {action["id"]: int(action["cost"]) for action in scenario["actions"]}
    baseline = expected_loss(scenario, ())
    standalone_gain = {
        action_id: baseline - expected_loss(scenario, (action_id,))
        for action_id in action_ids
    }
    policies = static_policy_actions(scenario)
    policies.update(
        {
            "standalone_gain": _fill_in_order(
                scenario,
                sorted(
                    action_ids,
                    key=lambda item: (standalone_gain[item], item),
                    reverse=True,
                ),
            ),
            "gain_per_rp": _fill_in_order(
                scenario,
                sorted(
                    action_ids,
                    key=lambda item: (
                        standalone_gain[item] / costs[item],
                        standalone_gain[item],
                        item,
                    ),
                    reverse=True,
                ),
            ),
        }
    )

    policies["marginal_gain"] = _greedy_marginal_actions(
        scenario, action_ids, costs, divide_by_cost=False
    )
    policies["marginal_gain_per_rp"] = _greedy_marginal_actions(
        scenario, action_ids, costs, divide_by_cost=True
    )

    legal_sets = legal_action_sets(scenario)
    policies["additive_knapsack"] = list(
        max(
            legal_sets,
            key=lambda actions: (
                sum(standalone_gain[action_id] for action_id in actions),
                -sum(costs[action_id] for action_id in actions),
                actions,
            ),
        )
    )

    if scenario.get("joint_effects"):
        policies.update(
            _interaction_policy_actions(
                scenario, action_ids, costs, standalone_gain
            )
        )
    return policies


def challenge_v2_quality(scenario: dict[str, Any]) -> dict[str, Any]:
    ranked = sorted(
        (expected_loss(scenario, actions), actions)
        for actions in legal_action_sets(scenario)
    )
    forecasts = execution_rates(scenario)
    baseline = expected_loss(scenario, ())
    oracle = ranked[0][0]

    def normalized_policy_score(actions: list[str]) -> float:
        chosen = expected_loss(scenario, actions)
        if isclose(baseline, oracle):
            return 1.0 if isclose(chosen, oracle) else 0.0
        return max(0.0, min(1.0, (baseline - chosen) / (baseline - oracle)))

    shortcut_actions = shortcut_policy_actions(scenario)
    shortcut_scores = {
        name: normalized_policy_score(actions)
        for name, actions in shortcut_actions.items()
    }
    probabilities = list(forecasts.values())
    costs = {action["id"]: int(action["cost"]) for action in scenario["actions"]}
    return {
        "oracle_gain": baseline - oracle,
        "runner_up_gap": ranked[1][0] - ranked[0][0],
        "probability_spread": max(probabilities) - min(probabilities),
        "max_shortcut_policy_score": max(shortcut_scores.values()),
        "shortcut_policy_scores": shortcut_scores,
        "distinct_shortcut_portfolios": len(
            {tuple(sorted(actions)) for actions in shortcut_actions.values()}
        ),
        "all_joint_effects_affordable": all(
            sum(costs[action_id] for action_id in effect["requires"])
            <= scenario["budget_rp"]
            for effect in scenario["joint_effects"]
        ),
        "oracle_actions": list(ranked[0][1]),
        "structural_fingerprint": structural_fingerprint(scenario),
    }


def passes_challenge_v2_gate(scenario: dict[str, Any]) -> bool:
    quality = challenge_v2_quality(scenario)
    return bool(
        quality["oracle_gain"] >= MIN_ORACLE_GAIN
        and quality["runner_up_gap"] >= MIN_RUNNER_UP_GAP
        and quality["probability_spread"] >= MIN_PROBABILITY_SPREAD
        and quality["max_shortcut_policy_score"] <= MAX_SHORTCUT_POLICY_SCORE
        and quality["distinct_shortcut_portfolios"]
        >= MIN_DISTINCT_SHORTCUT_PORTFOLIOS
        and quality["all_joint_effects_affordable"]
    )


def passes_pair_blind_v2_gate(scenario: dict[str, Any]) -> bool:
    """Apply the final gates while intentionally omitting pair-aware selection."""
    quality = challenge_v2_quality(scenario)
    scores = {
        name: score
        for name, score in quality["shortcut_policy_scores"].items()
        if name != "best_joint_pair"
    }
    actions = {
        name: tuple(sorted(selected))
        for name, selected in shortcut_policy_actions(scenario).items()
        if name != "best_joint_pair"
    }
    return bool(
        quality["oracle_gain"] >= MIN_ORACLE_GAIN
        and quality["runner_up_gap"] >= MIN_RUNNER_UP_GAP
        and quality["probability_spread"] >= MIN_PROBABILITY_SPREAD
        and max(scores.values()) <= MAX_SHORTCUT_POLICY_SCORE
        and len(set(actions.values())) >= MIN_DISTINCT_SHORTCUT_PORTFOLIOS
    )


def find_challenge_v2_seeds(count: int = 12) -> tuple[int, ...]:
    """Return the first seeds satisfying the frozen, model-free selection rule."""
    selected = []
    seed = SEARCH_START
    while len(selected) < count:
        if passes_challenge_v2_gate(build_construct_challenge_v2_cell(seed)):
            selected.append(seed)
        seed += 1
    return tuple(selected)


def find_pair_blind_v2_seeds(count: int = 12) -> tuple[int, ...]:
    """Reconstruct the candidate set produced when pair-aware selection is omitted."""
    selected = []
    seed = SEARCH_START
    while len(selected) < count:
        if passes_pair_blind_v2_gate(build_construct_challenge_v2_cell(seed)):
            selected.append(seed)
        seed += 1
    return tuple(selected)


def construct_challenge_v2_variants() -> list[dict[str, Any]]:
    variants = []
    for seed in CONSTRUCT_CHALLENGE_V2_SEEDS:
        base = build_construct_challenge_v2_cell(seed)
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


def construct_challenge_v2_receipt() -> dict[str, Any]:
    scenarios = [
        build_construct_challenge_v2_cell(seed)
        for seed in CONSTRUCT_CHALLENGE_V2_SEEDS
    ]
    rows = [challenge_v2_quality(scenario) for scenario in scenarios]
    policy_names = sorted(rows[0]["shortcut_policy_scores"])
    oracle_actions = Counter(
        action for row in rows for action in row["oracle_actions"]
    )
    return {
        "protocol_version": CONSTRUCT_CHALLENGE_V2_PROTOCOL,
        "selection_rule": (
            f"first 12 seeds at or above {SEARCH_START} passing all published gates; "
            "no model or human outputs used"
        ),
        "seeds": list(CONSTRUCT_CHALLENGE_V2_SEEDS),
        "criteria": {
            "minimum_oracle_gain": MIN_ORACLE_GAIN,
            "minimum_runner_up_gap": MIN_RUNNER_UP_GAP,
            "minimum_probability_spread": MIN_PROBABILITY_SPREAD,
            "maximum_shortcut_policy_score": MAX_SHORTCUT_POLICY_SCORE,
            "minimum_distinct_shortcut_portfolios": MIN_DISTINCT_SHORTCUT_PORTFOLIOS,
            "all_joint_effects_must_be_affordable": True,
        },
        "all_cells_pass": all(
            passes_challenge_v2_gate(scenario) for scenario in scenarios
        ),
        "observed": {
            "minimum_oracle_gain": min(row["oracle_gain"] for row in rows),
            "minimum_runner_up_gap": min(row["runner_up_gap"] for row in rows),
            "minimum_probability_spread": min(
                row["probability_spread"] for row in rows
            ),
            "maximum_shortcut_policy_score": max(
                row["max_shortcut_policy_score"] for row in rows
            ),
            "minimum_distinct_shortcut_portfolios": min(
                row["distinct_shortcut_portfolios"] for row in rows
            ),
            "all_joint_effects_affordable": all(
                row["all_joint_effects_affordable"] for row in rows
            ),
            "mean_shortcut_policy_scores": {
                policy: fmean(
                    row["shortcut_policy_scores"][policy] for row in rows
                )
                for policy in policy_names
            },
            "oracle_action_frequency": dict(sorted(oracle_actions.items())),
        },
    }


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _content_hash(value: Any) -> str:
    text = value if isinstance(value, str) else _canonical_json(value)
    return sha256(text.encode("utf-8")).hexdigest()


def _prompt_condition_receipt(condition: str) -> dict[str, Any]:
    # Local import avoids a module cycle: the environment dispatches to this
    # module only when ``suite='challenge_v2'`` is requested.
    from .hedgemony_bench import SYSTEM_PROMPT, UNCUED_SYSTEM_PROMPT, build_dataset

    system_prompt = SYSTEM_PROMPT if condition == "cued" else UNCUED_SYSTEM_PROMPT
    rows = [
        dict(row)
        for row in build_dataset(suite="challenge_v2", prompt_condition=condition)
    ]
    tasks = [
        {
            "episode_id": row["info"]["episode_id"],
            "prompt_sha256": _content_hash(system_prompt + "\n\n" + row["question"]),
            "answer_sha256": _content_hash(json.loads(row["answer"])),
        }
        for row in rows
    ]
    return {
        "condition": condition,
        "system_prompt_sha256": _content_hash(system_prompt),
        "tasks": len(tasks),
        "task_root_sha256": _content_hash(tasks),
    }


def audit_v1_shortcuts() -> dict[str, Any]:
    """Record the post-hoc shortcut failure without changing v1 artifacts."""
    per_policy: dict[str, list[float]] = {}
    oracle_hits: dict[str, int] = {}
    per_cell_maximum = []
    for seed in CONSTRUCT_CHALLENGE_SEEDS:
        scenario = build_strategic_cell(seed)
        legal_sets = legal_action_sets(scenario)
        baseline = expected_loss(scenario, ())
        oracle_loss, oracle_actions = min(
            (expected_loss(scenario, actions), actions) for actions in legal_sets
        )
        denominator = baseline - oracle_loss
        cell_scores = []
        for policy, actions in shortcut_policy_actions(scenario).items():
            chosen_loss = expected_loss(scenario, actions)
            if isclose(denominator, 0.0):
                score = 1.0 if isclose(chosen_loss, oracle_loss) else 0.0
            else:
                score = max(0.0, min(1.0, (baseline - chosen_loss) / denominator))
            per_policy.setdefault(policy, []).append(score)
            oracle_hits[policy] = oracle_hits.get(policy, 0) + int(
                set(actions) == set(oracle_actions)
            )
            cell_scores.append(score)
        per_cell_maximum.append(max(cell_scores))
    return {
        "status": "post-hoc diagnostic; v1 commitment and collected results unchanged",
        "cells": len(CONSTRUCT_CHALLENGE_SEEDS),
        "finding": (
            "v1 defeats its four preregistered static policies but does not defeat "
            "budget-aware marginal-gain shortcuts"
        ),
        "mean_policy_scores": {
            policy: fmean(scores) for policy, scores in sorted(per_policy.items())
        },
        "oracle_hits": dict(sorted(oracle_hits.items())),
        "mean_best_shortcut_score_per_cell": fmean(per_cell_maximum),
        "maximum_best_shortcut_score_per_cell": max(per_cell_maximum),
    }


def audit_rejected_pair_blind_v2_draft() -> dict[str, Any]:
    """Document the v2 draft rejected by the pair-aware adversary."""
    scores = []
    oracle_hits = 0
    for seed in REJECTED_PAIR_BLIND_V2_SEEDS:
        scenario = build_construct_challenge_v2_cell(seed)
        quality = challenge_v2_quality(scenario)
        scores.append(quality["shortcut_policy_scores"]["best_joint_pair"])
        oracle_hits += int(
            set(shortcut_policy_actions(scenario)["best_joint_pair"])
            == set(quality["oracle_actions"])
        )
    return {
        "status": "rejected before final v2 freeze; no evaluated-model or human collection",
        "seeds": list(REJECTED_PAIR_BLIND_V2_SEEDS),
        "finding": (
            "choosing the best affordable disclosed joint pair and greedily filling "
            "the remaining budget was too strong for this draft"
        ),
        "mean_best_joint_pair_score": fmean(scores),
        "maximum_best_joint_pair_score": max(scores),
        "oracle_hits": oracle_hits,
        "cells": len(scores),
    }


def build_construct_v2_commitment(*, verify_search: bool = False) -> dict[str, Any]:
    """Rebuild the complete prospective task and selection commitment."""
    if verify_search and find_challenge_v2_seeds() != CONSTRUCT_CHALLENGE_V2_SEEDS:
        raise ValueError("frozen v2 seeds are not the first seeds passing the gates")
    if verify_search and find_pair_blind_v2_seeds() != REJECTED_PAIR_BLIND_V2_SEEDS:
        raise ValueError(
            "rejected candidate seeds do not rebuild under the pair-blind gates"
        )
    body = {
        "schema_version": CONSTRUCT_CHALLENGE_V2_SCHEMA,
        "status": "frozen-awaiting-model-and-human-collection",
        "freeze_date": "2026-08-23",
        "supersession_boundary": (
            "v1 remains the immutable prompt-ablation result; v2 supersedes only "
            "the breadth of the anti-shortcut construct claim"
        ),
        "v1_posthoc_shortcut_audit": audit_v1_shortcuts(),
        "rejected_v2_draft_audit": audit_rejected_pair_blind_v2_draft(),
        "challenge_suite": construct_challenge_v2_receipt(),
        "prompt_conditions": [
            _prompt_condition_receipt("cued"),
            _prompt_condition_receipt("uncued"),
        ],
        "selection_disclosure": (
            "cells were selected only against the fourteen named deterministic "
            "shortcut policies; no evaluated-model completion, human response, "
            "condition effect, or prior v2 result entered selection"
        ),
        "interpretation_boundary": (
            "v2 defeats the frozen shortcuts, not exhaustive portfolio enumeration; "
            "all interactions and payoffs remain public and exactly recoverable"
        ),
        "execution_gate": (
            "model identities, conditions, repeats, output ceilings, retry policy, "
            "collection order, and maximum spend require a separate frozen run contract"
        ),
    }
    return {**body, "commitment_root_sha256": _content_hash(body)}
