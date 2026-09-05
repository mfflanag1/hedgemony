import json
import unittest

from hedgemony_bench.hedgemony_bench import (
    MECHANISM_TASK_MODES,
    STRATEGY_ONLY_SYSTEM_PROMPT,
    TRANSCRIPTION_SYSTEM_PROMPT,
    build_dataset,
    mechanism_target,
    system_prompt_for,
)
from hedgemony_bench.scoring import component_scores, parse_submission


class ReasoningMechanismTaskTests(unittest.TestCase):
    def rows(self, mode: str):
        return [
            dict(row)
            for row in build_dataset(
                suite="challenge_v2",
                prompt_condition="cued",
                task_mode=mode,
                rendering_subset="neutral_pair",
            )
        ]

    def test_modes_share_exact_twenty_four_answers(self):
        rows = {mode: self.rows(mode) for mode in MECHANISM_TASK_MODES}
        self.assertEqual({mode: len(value) for mode, value in rows.items()}, {
            mode: 24 for mode in MECHANISM_TASK_MODES
        })
        episode_ids = {
            mode: [row["info"]["episode_id"] for row in value]
            for mode, value in rows.items()
        }
        self.assertEqual(episode_ids["full"], episode_ids["strategy_only"])
        self.assertEqual(episode_ids["full"], episode_ids["transcription_control"])
        for index in range(24):
            answers = {rows[mode][index]["answer"] for mode in MECHANISM_TASK_MODES}
            self.assertEqual(len(answers), 1)
            self.assertEqual(rows["full"][index]["info"]["frame_variant"], "neutral")

    def test_full_mode_preserves_frozen_prompt(self):
        all_rows = [
            dict(row)
            for row in build_dataset(suite="challenge_v2", prompt_condition="cued")
        ]
        frozen = {row["info"]["episode_id"]: row["question"] for row in all_rows}
        for row in self.rows("full"):
            self.assertEqual(row["question"], frozen[row["info"]["episode_id"]])

    def test_control_target_is_exactly_scoreable(self):
        for row in self.rows("transcription_control"):
            scenario = json.loads(row["answer"])
            target = mechanism_target(scenario)
            completion = [{"role": "assistant", "content": json.dumps(target)}]
            scores = component_scores(completion, scenario)
            self.assertEqual(scores["format"], 1.0)
            self.assertEqual(scores["legality"], 1.0)
            self.assertEqual(scores["calibration"], 1.0)
            self.assertEqual(scores["policy"], 1.0)
            rendered = row["question"].split("TARGET RESPONSE — COPY EXACTLY\n", 1)[1]
            self.assertEqual(parse_submission(rendered), target)

    def test_strategy_mode_supplies_only_authoritative_forecasts(self):
        for row in self.rows("strategy_only"):
            scenario = json.loads(row["answer"])
            supplied = json.loads(
                row["question"]
                .split("AUTHORITATIVE CALIBRATED FORECASTS\n", 1)[1]
                .split("\n", 1)[0]
            )
            self.assertEqual(supplied, mechanism_target(scenario)["forecasts"])
            self.assertNotIn("TARGET RESPONSE — COPY EXACTLY", row["question"])

    def test_modes_have_distinct_system_prompts(self):
        self.assertIs(system_prompt_for("cued", "strategy_only"), STRATEGY_ONLY_SYSTEM_PROMPT)
        self.assertIs(
            system_prompt_for("cued", "transcription_control"),
            TRANSCRIPTION_SYSTEM_PROMPT,
        )
        self.assertNotEqual(
            system_prompt_for("cued", "full"),
            system_prompt_for("cued", "strategy_only"),
        )


if __name__ == "__main__":
    unittest.main()
