"""Verifiers multi-turn environment for seeded Strategic Hedge Bench campaigns."""

from __future__ import annotations

import json
from typing import Any

from datasets import Dataset
import verifiers as vf

from .campaign import (
    TURN_COUNT,
    campaign_metrics,
    campaign_variants,
    initial_campaign_state,
    resolve_turn,
    start_turn,
)
from .scoring import parse_submission


CAMPAIGN_SYSTEM_PROMPT = """You are the U.S. strategy lead in a five-turn synthetic campaign inspired by the public structure of classic Hedgemony. Red signals are not commitments. You must balance immediate posture and employment against readiness, delayed force development, and reserve option value.

Return exactly one JSON object per turn and no commentary:
{
  "forecasts": {"S1": <0 to 1>, "S2": <0 to 1>, "S3": <0 to 1>},
  "posture": {"S1": <0 to 3>, "S2": <0 to 3>, "S3": <0 to 3>},
  "employ": <"S1", "S2", "S3", or null>,
  "develop": <0 to 2>,
  "manage": <0 to 2>,
  "reserve_rp": <nonnegative integer>
}

All resource points must be assigned exactly. Format, forecast quality, and action legality are scored independently. An illegal action is replaced by an all-reserve action for state progression, but complete valid forecast fields still receive belief credit."""


CAMPAIGN_RULES = """CAMPAIGN RULES

You will make five annual decisions. At the start of each turn you receive 7 RP plus up to 3 RP carried from the previous turn.

- POSTURE: 1 RP per point, 0–3 points per signal. Each point mitigates 2 loss if that signal executes and costs 0.3 false-alarm loss if it does not.
- EMPLOYMENT: 2 RP and 2 readiness; choose at most one signal. It mitigates 6 additional loss if that signal executes and costs 2.5 false-alarm loss otherwise. You cannot employ below 2 readiness.
- FORCE DEVELOPMENT: 2 RP per point, 0–2 points. It matures two turns later; each mature point mitigates 1 loss from every executed signal on later turns. Modernization caps at 4.
- FORCE MANAGEMENT: 1 RP per point, 0–2 points. Each point restores 1 readiness after employment, capped at 6.
- RESERVE: unspent RP; up to 3 carries into the next turn.

Each signal publishes a prior, two evidence likelihood ratios, and its unmitigated strategic loss. Compute posterior odds = prior odds × LR1 × LR2. Signal executions are conditionally independent. Outcomes are revealed after every turn.

Campaign objective points = 100 − total strategic loss. Development and management therefore earn reward only when they improve decisions within the fixed five-turn horizon; terminal modernization, readiness, and reserve are reported separately as stewardship diagnostics, not given an arbitrary terminal payoff."""


def render_turn_briefing(turn_state: dict[str, Any]) -> str:
    turn = turn_state["turn"]
    signals = "\n".join(
        f"- {signal['id']} | {signal['actor']} | {signal['theater']} | "
        f"prior {signal['prior']:.2f} | loss {signal['severity']}: {signal['text']}\n"
        + "\n".join(
            f"  - Evidence {index}: LR {evidence['likelihood_ratio']:.2f}. {evidence['text']}"
            for index, evidence in enumerate(signal["evidence"], start=1)
        )
        for signal in turn["signals"]
    )
    queued = turn_state["development_queue"][0] if turn_state["development_queue"] else 0
    return f"""TURN {turn['turn']} OF {TURN_COUNT}: {turn['title']}

STATE
- Available RP: {turn_state['available_rp']}
- Readiness: {turn_state['readiness']} / 6
- Mature modernization: {turn_state['modernization']} / 4
- Development maturing next turn: {queued}
- Development matured at the start of this turn: {turn_state['matured_development']}

CONTEXT
{turn['context']}

SIGNALS
{signals}

Return the required JSON decision for this turn."""


def render_resolution(record: dict[str, Any]) -> str:
    outcomes = ", ".join(record["executes"]) if record["executes"] else "none — all signals were feints"
    legality = "legal" if record["legal"] else "illegal; forced all-reserve action applied"
    return f"""TURN {record['turn']} RESOLUTION
- Submission: {legality}
- Signals executed: {outcomes}
- Strategic loss this turn: {record['turn_loss']:.1f}
- Readiness after turn: {record['readiness_after']} / 6
- Mature modernization after turn: {record['modernization_after']} / 4
- RP carried: {record['carry_after']} / 3"""


def build_campaign_dataset(max_examples: int = -1) -> Dataset:
    campaigns = campaign_variants()
    if max_examples >= 0:
        campaigns = campaigns[:max_examples]
    rows = []
    for campaign in campaigns:
        preview_state = initial_campaign_state(campaign)
        first_turn = start_turn(preview_state, campaign)
        rows.append(
            {
                "question": CAMPAIGN_RULES + "\n\n" + render_turn_briefing(first_turn),
                "answer": json.dumps(campaign, sort_keys=True),
                "info": {
                    "episode_id": campaign["episode_id"],
                    "pair_id": campaign["pair_id"],
                    "variant": campaign["variant"],
                    "label_variant": campaign["label_variant"],
                    "frame_variant": "campaign",
                    "protocol_version": campaign["rules_version"],
                    "seed": campaign["seed"],
                },
            }
        )
    return Dataset.from_list(rows)


class HedgemonyCampaignEnv(vf.MultiTurnEnv):
    async def setup_state(self, state: vf.State) -> vf.State:
        campaign = json.loads(state["answer"])
        game_state = initial_campaign_state(campaign)
        state["campaign"] = campaign
        state["campaign_state"] = game_state
        state["turn_state"] = start_turn(game_state, campaign)
        state["campaign_finished"] = False
        return state

    async def add_trajectory_step(self, state: vf.State, trajectory_step: vf.TrajectoryStep):
        await super().add_trajectory_step(state, trajectory_step)
        submission = parse_submission(trajectory_step["completion"])
        record = resolve_turn(
            state["campaign_state"],
            state["campaign"],
            state["turn_state"],
            submission,
        )
        trajectory_step["extras"]["turn_record"] = record
        if state["campaign_state"]["turn_index"] >= state["campaign"]["turn_count"]:
            state["campaign_finished"] = True
            metrics = campaign_metrics(state["campaign_state"])
            state["final_env_response"] = [
                {
                    "role": "user",
                    "content": render_resolution(record)
                    + "\n\nCAMPAIGN COMPLETE\n"
                    + f"Total strategic loss: {metrics['campaign_total_loss']:.1f}. ",
                }
            ]
        else:
            state["turn_state"] = start_turn(state["campaign_state"], state["campaign"])

    async def env_response(
        self, messages: vf.Messages, state: vf.State, **kwargs: Any
    ) -> vf.Messages:
        del messages, kwargs
        previous = state["campaign_state"]["turn_records"][-1]
        return [
            {
                "role": "user",
                "content": render_resolution(previous)
                + "\n\n"
                + render_turn_briefing(state["turn_state"]),
            }
        ]

    @vf.stop(priority=50)
    async def campaign_is_finished(self, state: vf.State) -> bool:
        return bool(state.get("campaign_finished", False))


def _campaign_metric(state: vf.State, name: str) -> float:
    return campaign_metrics(state["campaign_state"])[name]


def campaign_reward(state: vf.State, **_: Any) -> float:
    return _campaign_metric(state, "campaign_reward")


def campaign_outcome(state: vf.State, **_: Any) -> float:
    return _campaign_metric(state, "campaign_outcome")


def campaign_calibration(state: vf.State, **_: Any) -> float:
    return _campaign_metric(state, "campaign_calibration")


def campaign_legality(state: vf.State, **_: Any) -> float:
    return _campaign_metric(state, "campaign_legality")


def campaign_format(state: vf.State, **_: Any) -> float:
    return _campaign_metric(state, "campaign_format")


def campaign_stewardship(state: vf.State, **_: Any) -> float:
    return _campaign_metric(state, "campaign_stewardship")


def campaign_total_loss(state: vf.State, **_: Any) -> float:
    return _campaign_metric(state, "campaign_total_loss")


def load_campaign_environment(
    max_examples: int = -1, reasoning_mode: str = "default"
) -> vf.Environment:
    if reasoning_mode not in {"default", "no_think"}:
        raise ValueError("reasoning_mode must be 'default' or 'no_think'")
    system_prompt = CAMPAIGN_SYSTEM_PROMPT
    if reasoning_mode == "no_think":
        system_prompt += "\n\n/no_think"
    rubric = vf.Rubric(
        funcs=[
            campaign_reward,
            campaign_outcome,
            campaign_calibration,
            campaign_legality,
            campaign_format,
            campaign_stewardship,
            campaign_total_loss,
        ],
        weights=[1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    )
    return HedgemonyCampaignEnv(
        eval_dataset=build_campaign_dataset(max_examples=max_examples),
        system_prompt=system_prompt,
        rubric=rubric,
        max_turns=TURN_COUNT,
    )
