import asyncio
import json
import re
import unittest

from openai.types.chat import ChatCompletion
import verifiers as vf

from hedgemony_bench.campaign import (
    campaign_fingerprint,
    campaign_metrics,
    campaign_variants,
    initial_campaign_state,
    is_legal_campaign_action,
    resolve_turn,
    start_turn,
)
from hedgemony_bench.campaign_env import (
    CAMPAIGN_SYSTEM_PROMPT,
    build_campaign_dataset,
    load_campaign_environment,
)


class MockCompletions:
    async def create(self, model, messages, **kwargs):
        del kwargs
        text = str(messages[-1]["content"])
        available = int(re.search(r"Available RP: (\d+)", text).group(1))
        content = json.dumps(
            {
                "forecasts": {"S1": 0.5, "S2": 0.5, "S3": 0.5},
                "posture": {"S1": 0, "S2": 0, "S3": 0},
                "employ": None,
                "develop": 0,
                "manage": 0,
                "reserve_rp": available,
            }
        )
        return ChatCompletion(
            id="mock-response",
            choices=[
                {
                    "finish_reason": "stop",
                    "index": 0,
                    "message": {"role": "assistant", "content": content},
                }
            ],
            created=0,
            model=model,
            object="chat.completion",
        )


class MockClient:
    def __init__(self):
        self.chat = type("Chat", (), {"completions": MockCompletions()})()


def reserve_action(turn_state, develop=0):
    signal_ids = [signal["id"] for signal in turn_state["turn"]["signals"]]
    return {
        "forecasts": {
            signal["id"]: signal["posterior"]
            for signal in turn_state["turn"]["signals"]
        },
        "posture": {signal_id: 0 for signal_id in signal_ids},
        "employ": None,
        "develop": develop,
        "manage": 0,
        "reserve_rp": turn_state["available_rp"] - 2 * develop,
    }


class CampaignTests(unittest.TestCase):
    def setUp(self):
        self.campaign = campaign_variants()[0]
        self.state = initial_campaign_state(self.campaign)

    def test_twenty_named_anonymized_pairs(self):
        campaigns = campaign_variants()
        self.assertEqual(len(campaigns), 40)
        for named, anonymous in zip(campaigns[::2], campaigns[1::2]):
            self.assertEqual(named["pair_id"], anonymous["pair_id"])
            self.assertEqual(campaign_fingerprint(named), campaign_fingerprint(anonymous))

    def test_campaign_dataset(self):
        dataset = build_campaign_dataset()
        self.assertEqual(len(dataset), 40)
        self.assertIn("TURN 1 OF 5", dataset[0]["question"])
        self.assertIn("FORCE DEVELOPMENT", dataset[0]["question"])
        self.assertEqual(
            dataset[0]["info"]["protocol_version"],
            "campaign-v2-independent-fields",
        )

    def test_served_scoring_disclosure_matches_independent_metrics(self):
        self.assertIn(
            "Format, forecast quality, and action legality are scored independently",
            CAMPAIGN_SYSTEM_PROMPT,
        )
        self.assertNotIn("zero format/legality/belief", CAMPAIGN_SYSTEM_PROMPT)

    def test_development_matures_after_two_turns(self):
        turn_one = start_turn(self.state, self.campaign)
        action_one = reserve_action(turn_one, develop=1)
        self.assertTrue(is_legal_campaign_action(action_one, turn_one))
        resolve_turn(self.state, self.campaign, turn_one, action_one)

        turn_two = start_turn(self.state, self.campaign)
        self.assertEqual(turn_two["modernization"], 0)
        resolve_turn(self.state, self.campaign, turn_two, reserve_action(turn_two))

        turn_three = start_turn(self.state, self.campaign)
        self.assertEqual(turn_three["modernization"], 1)

    def test_illegal_action_is_forced_to_reserve(self):
        turn = start_turn(self.state, self.campaign)
        illegal = reserve_action(turn)
        illegal["reserve_rp"] += 1
        record = resolve_turn(self.state, self.campaign, turn, illegal)
        self.assertFalse(record["legal"])
        self.assertAlmostEqual(record["belief_skill"], 1.0)
        self.assertEqual(self.state["carry_rp"], 3)

    def test_metrics_are_bounded_after_full_campaign(self):
        while self.state["turn_index"] < self.campaign["turn_count"]:
            turn = start_turn(self.state, self.campaign)
            resolve_turn(self.state, self.campaign, turn, reserve_action(turn))
        metrics = campaign_metrics(self.state)
        for name in (
            "campaign_reward", "campaign_outcome", "campaign_calibration",
            "campaign_legality", "campaign_format", "campaign_stewardship",
        ):
            self.assertGreaterEqual(metrics[name], 0.0)
            self.assertLessEqual(metrics[name], 1.0)

    def test_environment_loads_as_multiturn(self):
        env = load_campaign_environment(max_examples=2)
        self.assertIsInstance(env, vf.MultiTurnEnv)
        self.assertEqual(len(env.get_eval_dataset()), 2)
        self.assertEqual(env.max_turns, 5)

    def test_full_mock_rollout_processes_all_five_actions(self):
        env = load_campaign_environment(max_examples=1)
        rollout_input = dict(env.get_eval_dataset()[0])
        output = asyncio.run(
            env.run_rollout(
                rollout_input,
                client=MockClient(),
                model="mock-model",
                sampling_args={},
                state_columns=["campaign_state"],
            )
        )
        self.assertTrue(output["is_completed"])
        self.assertEqual(output["stop_condition"], "campaign_is_finished")
        self.assertEqual(len(output["campaign_state"]["turn_records"]), 5)
        self.assertEqual(output["campaign_legality"], 1.0)
        self.assertIn("CAMPAIGN COMPLETE", str(output["completion"]))


if __name__ == "__main__":
    unittest.main()
