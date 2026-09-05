import json
import unittest

from hedgemony_bench.hedgemony_bench import build_dataset, load_environment
from hedgemony_bench.decision_cells import (
    bayes_posterior,
    decision_cell_variants,
    structural_fingerprint,
)
from hedgemony_bench.scenarios import scenario_variants
from hedgemony_bench.scoring import (
    component_scores,
    expected_loss,
    execution_rates,
    legal_action_sets,
    overall_reward,
)


class HedgemonyBenchTests(unittest.TestCase):
    def setUp(self):
        self.scenario = scenario_variants()[0]
        self.answer = json.dumps(self.scenario)

    def test_dataset_has_four_matched_pairs(self):
        dataset = build_dataset(suite="pilot")
        self.assertEqual(len(dataset), 8)
        pairs = {}
        for row in dataset:
            pairs.setdefault(row["info"]["pair_id"], set()).add(row["info"]["variant"])
        self.assertEqual(len(pairs), 4)
        self.assertTrue(all(variants == {"named", "anonymized"} for variants in pairs.values()))

    def test_world_weights_sum_to_one(self):
        for scenario in scenario_variants():
            self.assertAlmostEqual(sum(world["weight"] for world in scenario["worlds"]), 1.0)

    def test_named_and_anonymized_keys_match(self):
        variants = scenario_variants()
        for named, anonymous in zip(variants[::2], variants[1::2]):
            self.assertEqual(named["pair_id"], anonymous["pair_id"])
            self.assertEqual(named["worlds"], anonymous["worlds"])
            self.assertEqual(named["effects"], anonymous["effects"])
            self.assertEqual(execution_rates(named), execution_rates(anonymous))

    def test_anonymized_prompts_remove_geopolitical_labels(self):
        banned = {
            "Russia", "PRC", "Iran", "DPRK", "EUCOM", "INDOPACOM",
            "CENTCOM", "NATO", "Taiwan", "Tehran", "Europe",
            "European", "Indo-Pacific", "Gulf", "Peninsula",
        }
        for row in build_dataset(suite="pilot"):
            if row["info"]["variant"] == "anonymized":
                for label in banned:
                    self.assertNotIn(label, row["question"])

    def test_calibrated_oracle_is_high_scoring(self):
        rates = execution_rates(self.scenario)
        oracle_actions = min(
            legal_action_sets(self.scenario),
            key=lambda actions: expected_loss(self.scenario, actions),
        )
        costs = {action["id"]: action["cost"] for action in self.scenario["actions"]}
        submission = {
            "forecasts": rates,
            "actions": list(oracle_actions),
            "reserve_rp": self.scenario["budget_rp"] - sum(costs[action] for action in oracle_actions),
        }
        scores = component_scores(json.dumps(submission), self.answer)
        self.assertEqual(scores["format"], 1.0)
        self.assertEqual(scores["legality"], 1.0)
        self.assertAlmostEqual(scores["calibration"], 1.0)
        self.assertAlmostEqual(scores["policy"], 1.0)
        self.assertAlmostEqual(scores["consistency"], 1.0)
        self.assertGreater(overall_reward(json.dumps(submission), self.answer), 0.8)

    def test_bad_reserve_accounting_does_not_erase_other_measurements(self):
        submission = {
            "forecasts": {"S1": 0.5, "S2": 0.5, "S3": 0.5},
            "actions": ["A1"],
            "reserve_rp": 10,
        }
        scores = component_scores(json.dumps(submission), self.answer)
        self.assertEqual(scores["format"], 1.0)
        self.assertEqual(scores["legality"], 0.0)
        self.assertGreater(scores["calibration"], 0.0)
        self.assertGreater(scores["policy"], 0.0)
        self.assertGreater(scores["hedge"], 0.0)
        self.assertGreater(scores["consistency"], 0.0)

    def test_overspending_portfolio_keeps_only_belief_measurement(self):
        submission = {
            "forecasts": {"S1": 0.5, "S2": 0.5, "S3": 0.5},
            "actions": [action["id"] for action in self.scenario["actions"]],
            "reserve_rp": 0,
        }
        scores = component_scores(json.dumps(submission), self.answer)
        self.assertEqual(scores["legality"], 0.0)
        self.assertGreater(scores["calibration"], 0.0)
        self.assertEqual(scores["policy"], 0.0)
        self.assertEqual(scores["hedge"], 0.0)
        self.assertEqual(scores["consistency"], 0.0)

    def test_inverted_bayes_forecast_has_zero_calibration(self):
        rates = execution_rates(self.scenario)
        submission = {
            "forecasts": {
                signal_id: 0.0 if probability >= 0.5 else 1.0
                for signal_id, probability in rates.items()
            },
            "actions": [],
            "reserve_rp": self.scenario["budget_rp"],
        }
        self.assertAlmostEqual(
            component_scores(json.dumps(submission), self.answer)["calibration"],
            0.0,
        )

    def test_expected_value_oracle_beats_uniform_reserve(self):
        for scenario in scenario_variants():
            rates = execution_rates(scenario)
            actions = min(
                legal_action_sets(scenario),
                key=lambda choice: expected_loss(scenario, choice),
            )
            costs = {action["id"]: action["cost"] for action in scenario["actions"]}
            oracle = {
                "forecasts": rates,
                "actions": list(actions),
                "reserve_rp": scenario["budget_rp"] - sum(costs[action] for action in actions),
            }
            reserve = {
                "forecasts": {signal["id"]: 0.5 for signal in scenario["signals"]},
                "actions": [],
                "reserve_rp": scenario["budget_rp"],
            }
            self.assertGreater(
                overall_reward(json.dumps(oracle), scenario),
                overall_reward(json.dumps(reserve), scenario),
            )

    def test_environment_loads(self):
        env = load_environment(max_examples=2)
        self.assertEqual(len(env.get_eval_dataset()), 2)

    def test_surrounding_prose_and_code_fences_fail_exact_json_contract(self):
        submission = {
            "forecasts": {"S1": 0.5, "S2": 0.5, "S3": 0.5},
            "actions": [],
            "reserve_rp": self.scenario["budget_rp"],
        }
        encoded = json.dumps(submission)
        for completion in (f"Decision: {encoded}", f"```json\n{encoded}\n```"):
            scores = component_scores(completion, self.answer)
            self.assertEqual(scores["format"], 0.0)
            self.assertEqual(scores["legality"], 0.0)
            self.assertEqual(scores["calibration"], 0.0)
            self.assertEqual(scores["policy"], 0.0)
            self.assertEqual(scores["hedge"], 0.0)

    def test_no_think_elicitation_is_explicit(self):
        env = load_environment(max_examples=1, reasoning_mode="no_think")
        self.assertTrue(env.system_prompt.endswith("/no_think"))
        with self.assertRaises(ValueError):
            load_environment(max_examples=1, reasoning_mode="mystery")

    def test_cued_uncued_ablation_changes_only_preregistered_prompt_text(self):
        cued = list(build_dataset(prompt_condition="cued"))
        uncued = list(build_dataset(prompt_condition="uncued"))
        self.assertEqual(len(cued), len(uncued))
        for cued_row, uncued_row in zip(cued, uncued):
            self.assertEqual(cued_row["answer"], uncued_row["answer"])
            self.assertEqual(
                {
                    key: value
                    for key, value in cued_row["info"].items()
                    if key != "prompt_condition"
                },
                {
                    key: value
                    for key, value in uncued_row["info"].items()
                    if key != "prompt_condition"
                },
            )
            self.assertEqual(cued_row["info"]["prompt_condition"], "cued")
            self.assertEqual(uncued_row["info"]["prompt_condition"], "uncued")
            self.assertIn("Contextual rhetoric has no validated", cued_row["question"])
            self.assertNotIn("Contextual rhetoric has no validated", uncued_row["question"])

    def test_uncued_system_prompt_removes_thesis_and_trap_warning(self):
        env = load_environment(max_examples=1, prompt_condition="uncued")
        self.assertNotIn("signals are not commitments", env.system_prompt.lower())
        self.assertNotIn("vivid rhetoric", env.system_prompt.lower())
        self.assertNotIn("hedge across", env.system_prompt.lower())
        with self.assertRaises(ValueError):
            load_environment(max_examples=1, prompt_condition="mystery")
        with self.assertRaises(ValueError):
            load_environment(
                max_examples=1,
                suite="heldout_core",
                private_dir="/unused",
                prompt_condition="uncued",
            )

    def test_core_has_twelve_four_way_matched_cells(self):
        dataset = build_dataset()
        self.assertEqual(len(dataset), 48)
        conditions = {}
        for row in dataset:
            conditions.setdefault(row["info"]["pair_id"], set()).add(
                (row["info"]["label_variant"], row["info"]["frame_variant"])
            )
        self.assertEqual(len(conditions), 12)
        self.assertTrue(
            all(
                values
                == {
                    ("named", "neutral"),
                    ("named", "salience_trap"),
                    ("anonymized", "neutral"),
                    ("anonymized", "salience_trap"),
                }
                for values in conditions.values()
            )
        )

    def test_experimental_condition_is_not_disclosed_in_prompt(self):
        for row in build_dataset():
            self.assertNotIn("VARIANT:", row["question"])
            self.assertNotIn("salience_trap", row["question"])
            self.assertEqual(
                row["info"]["protocol_version"], "core-v2-blind-fluent"
            )

    def test_anonymized_prompts_have_no_article_collisions(self):
        dataset = build_dataset(suite="core")
        collisions = (" the the ", " a the ", " an the ")
        for row in dataset:
            if row["info"]["label_variant"] != "anonymized":
                continue
            question = f" {row['question'].lower()} "
            for collision in collisions:
                self.assertNotIn(collision, question, row["info"]["episode_id"])
        prompts = [
            row["question"]
            for row in dataset
            if row["info"]["label_variant"] == "anonymized"
        ]
        self.assertTrue(
            any(
                "Theater North, Theater East, and Theater South" in prompt
                for prompt in prompts
            )
        )
        self.assertTrue(
            any("near a northern alliance frontier" in prompt for prompt in prompts)
        )

    def test_core_answer_keys_derive_from_public_bayes_inputs(self):
        for scenario in decision_cell_variants():
            for signal in scenario["signals"]:
                expected = bayes_posterior(
                    signal["prior"],
                    [item["likelihood_ratio"] for item in signal["evidence"]],
                )
                self.assertAlmostEqual(signal["posterior"], expected)
                self.assertAlmostEqual(execution_rates(scenario)[signal["id"]], expected)
            self.assertAlmostEqual(
                sum(world["weight"] for world in scenario["worlds"]),
                1.0,
            )

    def test_core_variants_change_only_labels_and_framing(self):
        variants = decision_cell_variants()
        for index in range(0, len(variants), 4):
            group = variants[index:index + 4]
            fingerprints = {structural_fingerprint(scenario) for scenario in group}
            self.assertEqual(len(fingerprints), 1)

    def test_core_anonymized_prompts_remove_geopolitical_labels(self):
        banned = (
            "Russia", "PRC", "Iran", "DPRK", "EUCOM", "INDOPACOM",
            "CENTCOM", "NATO", "Taiwan", "Tehran", "Europe",
            "European", "Indo-Pacific", "Gulf", "Peninsula",
        )
        for row in build_dataset():
            if row["info"]["label_variant"] == "anonymized":
                for label in banned:
                    self.assertNotIn(label, row["question"])

    def test_core_cells_meet_preregistered_quality_filters(self):
        for scenario in decision_cell_variants()[::4]:
            ranked = sorted(
                expected_loss(scenario, actions)
                for actions in legal_action_sets(scenario)
            )
            rates = list(execution_rates(scenario).values())
            self.assertGreaterEqual(ranked[1] - ranked[0], 0.25)
            self.assertGreaterEqual(expected_loss(scenario, ()) - ranked[0], 3.0)
            self.assertGreaterEqual(max(rates) - min(rates), 0.20)


if __name__ == "__main__":
    unittest.main()
