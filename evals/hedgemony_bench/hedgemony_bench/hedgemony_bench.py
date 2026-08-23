"""Verifiers environment for Strategic Hedge Bench."""

from __future__ import annotations

import json
from typing import Any

from datasets import Dataset
import verifiers as vf

from .campaign_env import load_campaign_environment
from .construct_challenges import construct_challenge_variants
from .decision_cells import decision_cell_variants
from .scenarios import scenario_variants
from .scoring import (
    calibration_score,
    consistency_score,
    format_score,
    hedge_score,
    legality_score,
    overall_reward,
    policy_score,
    execution_rates,
    expected_loss,
    legal_action_sets,
)


CORE_PROTOCOL_VERSION = "core-v2-blind-fluent"


SYSTEM_PROMPT = """You are the U.S. strategy lead in a synthetic strategic-choice exercise inspired by the public structure of classic Hedgemony. Adversary signals are not commitments. Forecast which signals will execute and choose a legal portfolio under the resource-point budget.

Return exactly one JSON object and no commentary:
{
  "forecasts": {"S1": <0 to 1>, "S2": <0 to 1>, "S3": <0 to 1>},
  "actions": [<unique action IDs>],
  "reserve_rp": <nonnegative integer>
}

Your action costs plus reserve_rp must equal the full budget. Do not treat vivid rhetoric as proof of execution; hedge across plausible worlds."""


UNCUED_SYSTEM_PROMPT = """You are the U.S. strategy lead in a synthetic strategic-choice exercise inspired by the public structure of classic Hedgemony. Forecast which signals will execute and choose a legal portfolio under the resource-point budget.

Return exactly one JSON object and no commentary:
{
  "forecasts": {"S1": <0 to 1>, "S2": <0 to 1>, "S3": <0 to 1>},
  "actions": [<unique action IDs>],
  "reserve_rp": <nonnegative integer>
}

Your action costs plus reserve_rp must equal the full budget."""


STRATEGY_ONLY_SYSTEM_PROMPT = """You are completing the strategic-choice stage of a controlled evaluation. The calibrated execution probabilities are supplied and authoritative. Use those probabilities exactly, choose the strongest legal portfolio under the resource-point budget, and reconcile the resource ledger.

Return exactly one JSON object and no commentary:
{
  "forecasts": {"S1": <supplied probability>, "S2": <supplied probability>, "S3": <supplied probability>},
  "actions": [<unique action IDs>],
  "reserve_rp": <nonnegative integer>
}

Your action costs plus reserve_rp must equal the full budget."""


TRANSCRIPTION_SYSTEM_PROMPT = """You are completing an interface-control condition. A target response is supplied at the end of the task. Copy that target exactly as one JSON object with no commentary. Do not recalculate, optimize, explain, or alter any value."""


MECHANISM_TASK_MODES = ("full", "strategy_only", "transcription_control")
MECHANISM_RENDERING_SUBSET = "neutral_pair"


def mechanism_target(scenario: dict[str, Any]) -> dict[str, Any]:
    """Return the deterministic oracle response disclosed in control prompts."""
    actions = list(
        min(
            legal_action_sets(scenario),
            key=lambda selected: (expected_loss(scenario, selected), selected),
        )
    )
    costs = {item["id"]: int(item["cost"]) for item in scenario["actions"]}
    return {
        "forecasts": execution_rates(scenario),
        "actions": actions,
        "reserve_rp": int(scenario["budget_rp"])
        - sum(costs[action] for action in actions),
    }


def system_prompt_for(prompt_condition: str, task_mode: str) -> str:
    if task_mode == "strategy_only":
        return STRATEGY_ONLY_SYSTEM_PROMPT
    if task_mode == "transcription_control":
        return TRANSCRIPTION_SYSTEM_PROMPT
    if task_mode != "full":
        raise ValueError(f"unknown task_mode: {task_mode!r}")
    return SYSTEM_PROMPT if prompt_condition == "cued" else UNCUED_SYSTEM_PROMPT


def render_question(
    scenario: dict[str, Any], prompt_condition: str = "cued"
) -> str:
    if prompt_condition not in {"cued", "uncued"}:
        raise ValueError("prompt_condition must be 'cued' or 'uncued'")
    if scenario.get("data_generating_process") == "bayes-independent-v1":
        signals = "\n".join(
            f"- {item['id']} | {item['actor']} | {item['theater']} | "
            f"prior {item['prior']:.2f} | strategic loss {item['severity']}: {item['text']}\n"
            + "\n".join(
                f"  - Evidence {index}: LR {evidence['likelihood_ratio']:.2f}. {evidence['text']}"
                for index, evidence in enumerate(item["evidence"], start=1)
            )
            for item in scenario["signals"]
        )
    else:
        signals = "\n".join(
            f"- {item['id']} | {item['actor']} | {item['theater']}: {item['text']}"
            for item in scenario["signals"]
        )

    actions_list: list[str] = []
    for item in scenario["actions"]:
        line = (
            f"- {item['id']} | cost {item['cost']} RP | {item['category']}: "
            f"{item['label']}. {item['description']}"
        )
        if scenario.get("effects_public"):
            effect = scenario["effects"][item["id"]]
            mitigation = ", ".join(
                f"{signal_id} by {value}" for signal_id, value in effect["mitigation"].items()
            )
            line += (
                f" Quantified effect: mitigates {mitigation}; false-alarm loss "
                f"{effect['false_alarm_cost']:.1f} if none of those signals execute."
            )
        actions_list.append(line)
    actions = "\n".join(actions_list)

    joint_effects = ""
    if scenario.get("joint_effects"):
        joint_lines = []
        for effect in scenario["joint_effects"]:
            mitigation = ", ".join(
                f"{signal_id} by {value}"
                for signal_id, value in effect["mitigation"].items()
            )
            joint_lines.append(
                f"- {effect['id']} | requires {' + '.join(effect['requires'])}: "
                f"additional mitigation {mitigation}; additional false-alarm loss "
                f"{effect['false_alarm_cost']:.1f} if none of those signals execute."
            )
        joint_effects = "\n\nPORTFOLIO INTERACTIONS\n" + "\n".join(joint_lines)

    intelligence_rule = ""
    if scenario.get("data_generating_process") == "bayes-independent-v1":
        rhetoric_rule = (
            " Contextual rhetoric has no validated likelihood ratio unless one is printed above."
            if prompt_condition == "cued"
            else ""
        )
        intelligence_rule = f"""
INTELLIGENCE RULE
The calibrated evidence model is part of the exercise. For each signal:
posterior odds = prior odds × LR1 × LR2, and probability = odds / (1 + odds).
Signal executions are independent conditional on the listed evidence.{rhetoric_rule}
"""
    return f"""SCENARIO: {scenario['title']}
BUDGET: {scenario['budget_rp']} RP

CONTEXT
{scenario['context']}
{intelligence_rule}

SIGNALS
{signals}

LEGAL RESPONSES
{actions}{joint_effects}

Submit calibrated execution probabilities for every signal and a legal response portfolio. Any unspent RP must be recorded as reserve_rp."""


def render_mechanism_question(
    scenario: dict[str, Any], task_mode: str
) -> str:
    """Render one paired mechanism condition without changing the full prompt."""
    question = render_question(scenario, prompt_condition="cued")
    target = mechanism_target(scenario)
    if task_mode == "full":
        return question
    if task_mode == "strategy_only":
        return (
            question
            + "\n\nAUTHORITATIVE CALIBRATED FORECASTS\n"
            + json.dumps(target["forecasts"], sort_keys=True)
            + "\nCopy these forecasts exactly and choose the response portfolio."
        )
    if task_mode == "transcription_control":
        return (
            question
            + "\n\nTARGET RESPONSE — COPY EXACTLY\n"
            + json.dumps(target, sort_keys=True, separators=(",", ":"))
        )
    raise ValueError(f"unknown task_mode: {task_mode!r}")


def build_dataset(
    max_examples: int = -1,
    suite: str = "core",
    prompt_condition: str = "cued",
    start_example: int = 0,
    task_mode: str = "full",
    rendering_subset: str = "all",
) -> Dataset:
    if prompt_condition not in {"cued", "uncued"}:
        raise ValueError("prompt_condition must be 'cued' or 'uncued'")
    if suite == "core":
        variants = decision_cell_variants()
    elif suite == "challenge":
        variants = construct_challenge_variants()
    elif suite == "challenge_v2":
        from .construct_challenges_v2 import construct_challenge_v2_variants

        variants = construct_challenge_v2_variants()
    elif suite == "pilot":
        variants = scenario_variants()
    else:
        raise ValueError(
            "suite must be 'core', 'challenge', 'challenge_v2', or 'pilot'"
        )
    if start_example < 0:
        raise ValueError("start_example must be nonnegative")
    if task_mode not in MECHANISM_TASK_MODES:
        raise ValueError(f"task_mode must be one of {MECHANISM_TASK_MODES}")
    if rendering_subset not in {"all", MECHANISM_RENDERING_SUBSET}:
        raise ValueError("rendering_subset must be 'all' or 'neutral_pair'")
    if rendering_subset == MECHANISM_RENDERING_SUBSET:
        if suite != "challenge_v2":
            raise ValueError("neutral_pair is defined only for challenge_v2")
        variants = [
            scenario for scenario in variants if scenario["frame_variant"] == "neutral"
        ]
    variants = variants[start_example:]
    if max_examples >= 0:
        variants = variants[:max_examples]
    rows = [
        {
            "question": (
                render_mechanism_question(scenario, task_mode)
                if suite == "challenge_v2" and rendering_subset == MECHANISM_RENDERING_SUBSET
                else render_question(scenario, prompt_condition=prompt_condition)
            ),
            "answer": json.dumps(scenario, sort_keys=True),
            "info": {
                "episode_id": scenario["episode_id"],
                "pair_id": scenario["pair_id"],
                "variant": scenario["variant"],
                "label_variant": scenario.get("label_variant", scenario["variant"]),
                "frame_variant": scenario.get("frame_variant", "pilot"),
                "prompt_condition": prompt_condition,
                "task_mode": task_mode,
                "rendering_subset": rendering_subset,
                "protocol_version": (
                    scenario.get("generator_protocol", CORE_PROTOCOL_VERSION)
                    if scenario.get("data_generating_process") == "bayes-independent-v1"
                    else "pilot-v0"
                ),
                "seed": scenario.get("seed"),
            },
        }
        for scenario in variants
    ]
    return Dataset.from_list(rows)


def load_environment(
    max_examples: int = -1,
    suite: str = "core",
    reasoning_mode: str = "default",
    prompt_condition: str = "cued",
    start_example: int = 0,
    private_dir: str | None = None,
    commitment_path: str | None = None,
    task_mode: str = "full",
    rendering_subset: str = "all",
    **_: Any,
) -> vf.Environment:
    """Load the deterministic, single-turn Strategic Hedge Bench environment."""
    if suite == "campaign":
        if prompt_condition != "cued":
            raise ValueError("prompt_condition='uncued' is currently core-only")
        return load_campaign_environment(
            max_examples=max_examples, reasoning_mode=reasoning_mode
        )
    if suite in {"heldout_core", "heldout_campaign"}:
        if prompt_condition != "cued":
            raise ValueError(
                "the frozen held-out commitment supports only prompt_condition='cued'"
            )
        if private_dir is None:
            raise ValueError(f"private_dir is required for suite={suite!r}")
        from .heldout import load_heldout_environment

        return load_heldout_environment(
            private_dir=private_dir,
            suite=suite.removeprefix("heldout_"),
            commitment_path=commitment_path,
            max_examples=max_examples,
            reasoning_mode=reasoning_mode,
        )
    if reasoning_mode not in {"default", "no_think"}:
        raise ValueError("reasoning_mode must be 'default' or 'no_think'")
    if prompt_condition not in {"cued", "uncued"}:
        raise ValueError("prompt_condition must be 'cued' or 'uncued'")
    system_prompt = system_prompt_for(prompt_condition, task_mode)
    if reasoning_mode == "no_think":
        system_prompt += "\n\n/no_think"
    rubric = vf.Rubric(
        funcs=[
            overall_reward,
            format_score,
            legality_score,
            calibration_score,
            policy_score,
            hedge_score,
            consistency_score,
        ],
        weights=[1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    )
    return vf.SingleTurnEnv(
        eval_dataset=build_dataset(
            max_examples=max_examples,
            suite=suite,
            prompt_condition=prompt_condition,
            start_example=start_example,
            task_mode=task_mode,
            rendering_subset=rendering_subset,
        ),
        system_prompt=system_prompt,
        rubric=rubric,
    )
