import json
from copy import deepcopy
import unittest

from hedgemony_bench.hedgemony_bench import build_dataset
from hedgemony_bench.human_baseline import (
    CONDITIONS,
    make_confirmatory_batch,
    make_human_packet,
    score_human_responses,
    summarize_human_results,
)
from hedgemony_bench.scoring import expected_loss, execution_rates, legal_action_sets


class HumanBaselineTests(unittest.TestCase):
    GOVERNANCE_HASH = "a" * 64

    def _oracle_bundle(self, code, cohort="generalist", assignment_block=0):
        packet, key = make_human_packet(code, assignment_block)
        rows = {str(row["info"]["episode_id"]): row for row in build_dataset()}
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
            "participant_information_version": packet[
                "participant_information_version"
            ],
            "governance_record_sha256": self.GOVERNANCE_HASH,
            "cohort": cohort,
            "expertise_category": (
                "defense analysis"
                if cohort == "domain-expert"
                else "general quantitative"
            ),
            "confirmatory_attestations": {
                "informed_consent_and_deidentified_publication": True,
                "adult_and_voluntary": True,
                "no_prior_rendering_or_answer_key_exposure": True,
                "no_personal_or_confidential_information": True,
                "first_submission_only": True,
            },
            "responses": responses,
        }
        return score_human_responses(packet, key, response_bundle)

    def test_assignment_is_balanced_deterministic_and_blinded(self):
        packet, key = make_human_packet("HB-TEST-001", 2)
        repeated_packet, repeated_key = make_human_packet("HB-TEST-001", 2)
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
        self.assertEqual(
            {condition: conditions.count(condition) for condition in CONDITIONS},
            {condition: 3 for condition in CONDITIONS},
        )
        public_packet = json.dumps(packet)
        for leaked in (
            "episode_id",
            "pair_id",
            "salience_trap",
            "named-neutral",
            "anonymized",
        ):
            self.assertNotIn(leaked, public_packet)

    def test_confirmatory_batch_is_exact_balanced_and_non_evidentiary(self):
        batch = make_confirmatory_batch("SHB-TEST")
        repeated = make_confirmatory_batch("SHB-TEST")
        self.assertEqual(batch, repeated)
        self.assertEqual(batch["participant_count"], 36)
        self.assertEqual(
            batch["target_participants_by_cohort"],
            {"generalist": 24, "domain-expert": 12},
        )
        self.assertTrue(batch["assignment_balance_passes"])
        self.assertEqual(
            batch["observed_assignment_blocks_by_cohort"],
            {
                "generalist": {"0": 6, "1": 6, "2": 6, "3": 6},
                "domain-expert": {"0": 3, "1": 3, "2": 3, "3": 3},
            },
        )
        self.assertFalse(batch["responses_collected"])
        self.assertFalse(batch["confirmatory_evidence"])
        self.assertEqual(
            len({row["participant_id"] for row in batch["assignments"]}), 36
        )
        for assignment in batch["assignments"]:
            self.assertNotIn("assignment_block", assignment["packet"])
            self.assertEqual(
                assignment["assignment_key"]["assignment_block"],
                assignment["assignment_block"],
            )

    def test_confirmatory_batch_rejects_unsafe_prefix(self):
        for prefix in ("", "../escape", "with space", "x" * 33):
            with self.subTest(prefix=prefix):
                with self.assertRaisesRegex(ValueError, "participant_prefix"):
                    make_confirmatory_batch(prefix)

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
        summary = summarize_human_results(bundles, bootstrap_samples=200, seed=7)
        self.assertEqual(summary["participant_count"], 3)
        self.assertEqual(summary["underlying_cell_count"], 12)
        self.assertEqual(summary["cohorts"]["generalist"]["participant_count"], 2)
        self.assertEqual(summary["cohorts"]["domain-expert"]["participant_count"], 1)
        self.assertEqual(summary["cohorts"]["all"]["row_count"], 36)
        self.assertGreater(summary["cohorts"]["all"]["metrics"]["reward"]["mean"], 0.8)
        self.assertFalse(summary["confirmatory_gate"]["passes"])

    def test_summary_gate_requires_balanced_24_plus_12_confirmatory_cohort(self):
        bundles = [
            self._oracle_bundle(
                f"HB-GATE-G-{index}", "generalist", assignment_block=index % 4
            )
            for index in range(24)
        ] + [
            self._oracle_bundle(
                f"HB-GATE-E-{index}", "domain-expert", assignment_block=index % 4
            )
            for index in range(12)
        ]
        summary = summarize_human_results(bundles, bootstrap_samples=20, seed=9)
        self.assertTrue(summary["confirmatory_gate"]["passes"])
        self.assertTrue(summary["confirmatory_gate"]["assignment_balance_passes"])
        self.assertEqual(
            summary["confirmatory_gate"]["observed_participants_by_cohort"],
            {"generalist": 24, "domain-expert": 12},
        )
        self.assertEqual(
            summary["confirmatory_gate"]["observed_assignment_blocks_by_cohort"],
            {
                "generalist": {"0": 6, "1": 6, "2": 6, "3": 6},
                "domain-expert": {"0": 3, "1": 3, "2": 3, "3": 3},
            },
        )

    def test_free_text_expertise_and_ineligible_bundle_are_rejected(self):
        packet, key = make_human_packet("HB-TEST-PRIVACY", 0)
        rows = [
            {
                "item_id": item["item_id"],
                "elapsed_seconds": 1.0,
                "completion": {},
            }
            for item in packet["items"]
        ]
        responses = {
            "schema_version": packet["schema_version"],
            "protocol_version": packet["protocol_version"],
            "participant_id": packet["participant_id"],
            "participant_information_version": packet[
                "participant_information_version"
            ],
            "governance_record_sha256": self.GOVERNANCE_HASH,
            "cohort": "generalist",
            "expertise_category": "My employer and job title",
            "confirmatory_attestations": {
                "informed_consent_and_deidentified_publication": True,
                "adult_and_voluntary": True,
                "no_prior_rendering_or_answer_key_exposure": True,
                "no_personal_or_confidential_information": True,
                "first_submission_only": True,
            },
            "responses": rows,
        }
        with self.assertRaisesRegex(ValueError, "unsupported expertise_category"):
            score_human_responses(packet, key, responses)

        responses["expertise_category"] = "general quantitative"
        responses["confirmatory_attestations"][
            "no_prior_rendering_or_answer_key_exposure"
        ] = False
        bundle = score_human_responses(packet, key, responses)
        with self.assertRaisesRegex(ValueError, "ineligible participants"):
            summarize_human_results([bundle], bootstrap_samples=10)

    def test_summary_rejects_duplicate_participant(self):
        bundle = self._oracle_bundle("HB-SUMMARY-DUP")
        with self.assertRaisesRegex(ValueError, "duplicate human participant_id"):
            summarize_human_results([bundle, bundle], bootstrap_samples=10)

    def test_scorer_rejects_tampered_packet_and_assignment_key(self):
        packet, key = make_human_packet("HB-TEST-TAMPER", 0)
        responses = {
            "schema_version": packet["schema_version"],
            "protocol_version": packet["protocol_version"],
            "participant_id": packet["participant_id"],
            "participant_information_version": packet[
                "participant_information_version"
            ],
            "governance_record_sha256": self.GOVERNANCE_HASH,
            "cohort": "generalist",
            "expertise_category": "general quantitative",
            "confirmatory_attestations": {
                "informed_consent_and_deidentified_publication": True,
                "adult_and_voluntary": True,
                "no_prior_rendering_or_answer_key_exposure": True,
                "no_personal_or_confidential_information": True,
                "first_submission_only": True,
            },
            "responses": [
                {"item_id": item["item_id"], "elapsed_seconds": 1.0, "completion": {}}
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

        tampered_block = deepcopy(key)
        tampered_block["assignment_block"] = 1
        with self.assertRaisesRegex(ValueError, "assignment_block"):
            score_human_responses(packet, tampered_block, responses)


if __name__ == "__main__":
    unittest.main()
