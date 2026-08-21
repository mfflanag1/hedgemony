import json
from copy import deepcopy
import unittest

from hedgemony_bench.hedgemony_bench import build_dataset
from hedgemony_bench.human_baseline import (
    CONDITIONS,
    make_human_packet,
    score_human_responses,
    summarize_human_results,
)
from hedgemony_bench.scoring import expected_loss, execution_rates, legal_action_sets


class HumanBaselineTests(unittest.TestCase):
    def _oracle_bundle(self, code, cohort="generalist"):
        packet, key = make_human_packet(code)
        rows = {
            str(row["info"]["episode_id"]): row
            for row in build_dataset()
        }
        responses = []
        for item in key["items"]:
            source = rows[item["episode_id"]]
            scenario = json.loads(source["answer"])
            actions = min(
                legal_action_sets(scenario),
                key=lambda choice: expected_loss(scenario, choice),
            )
            costs = {action["id"]: action["cost"] for action in scenario["actions"]}
            responses.append(
                {
                    "item_id": item["item_id"],
                    "elapsed_seconds": 60.0,
                    "completion": {
                        "forecasts": execution_rates(scenario),
                        "actions": list(actions),
                        "reserve_rp": scenario["budget_rp"]
                        - sum(costs[action] for action in actions),
                    },
                }
            )
        response_bundle = {
            "schema_version": packet["schema_version"],
            "protocol_version": packet["protocol_version"],
            "participant_id": packet["participant_id"],
            "cohort": cohort,
            "self_reported_expertise": "synthetic test",
            "responses": responses,
        }
        return score_human_responses(packet, key, response_bundle)

    def test_assignment_is_balanced_deterministic_and_blinded(self):
        packet, key = make_human_packet("HB-TEST-001")
        repeated_packet, repeated_key = make_human_packet("HB-TEST-001")
        self.assertEqual(packet, repeated_packet)
        self.assertEqual(key, repeated_key)
        self.assertEqual(len(packet["items"]), 12)
        conditions = [
            next(
                condition
                for condition in CONDITIONS
                if item["episode_id"].endswith(condition)
            )
            for item in key["items"]
        ]
        self.assertEqual({condition: conditions.count(condition) for condition in CONDITIONS},
                         {condition: 3 for condition in CONDITIONS})
        public_packet = json.dumps(packet)
        for leaked in ("episode_id", "pair_id", "salience_trap", "named-neutral", "anonymized"):
            self.assertNotIn(leaked, public_packet)

    def test_oracle_human_bundle_scores_with_model_grader(self):
        metadata, scored = self._oracle_bundle("HB-TEST-ORACLE")
        self.assertEqual(metadata["num_examples"], 12)
        self.assertEqual(len(scored), 12)
        self.assertTrue(all(row["reward"] > 0.8 for row in scored))
        self.assertTrue(all(row["legality_score"] == 1.0 for row in scored))

    def test_summary_uses_participants_and_cells_as_units(self):
        bundles = [
            self._oracle_bundle("HB-SUMMARY-1", "generalist"),
            self._oracle_bundle("HB-SUMMARY-2", "generalist"),
            self._oracle_bundle("HB-SUMMARY-3", "domain-expert"),
        ]
        summary = summarize_human_results(
            bundles, bootstrap_samples=200, seed=7
        )
        self.assertEqual(summary["participant_count"], 3)
        self.assertEqual(summary["underlying_cell_count"], 12)
        self.assertEqual(summary["cohorts"]["generalist"]["participant_count"], 2)
        self.assertEqual(summary["cohorts"]["domain-expert"]["participant_count"], 1)
        self.assertEqual(summary["cohorts"]["all"]["row_count"], 36)
        self.assertGreater(summary["cohorts"]["all"]["metrics"]["reward"]["mean"], 0.8)

    def test_summary_rejects_duplicate_participant(self):
        bundle = self._oracle_bundle("HB-SUMMARY-DUP")
        with self.assertRaisesRegex(ValueError, "duplicate human participant_id"):
            summarize_human_results([bundle, bundle], bootstrap_samples=10)

    def test_scorer_rejects_tampered_packet_and_assignment_key(self):
        packet, key = make_human_packet("HB-TEST-TAMPER")
        responses = {
            "schema_version": packet["schema_version"],
            "protocol_version": packet["protocol_version"],
            "participant_id": packet["participant_id"],
            "responses": [
                {"item_id": item["item_id"], "completion": {}}
                for item in packet["items"]
            ],
        }

        tampered_packet = deepcopy(packet)
        tampered_packet["items"][0]["question"] += " TAMPERED"
        with self.assertRaisesRegex(ValueError, "packet question"):
            score_human_responses(tampered_packet, key, responses)

        tampered_key = deepcopy(key)
        first_episode = tampered_key["items"][0]["episode_id"]
        tampered_key["items"][0]["episode_id"] = tampered_key["items"][1]["episode_id"]
        tampered_key["items"][1]["episode_id"] = first_episode
        with self.assertRaisesRegex(ValueError, "item binding"):
            score_human_responses(packet, tampered_key, responses)


if __name__ == "__main__":
    unittest.main()
