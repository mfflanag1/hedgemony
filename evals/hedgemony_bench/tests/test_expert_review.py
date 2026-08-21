from copy import deepcopy
import json
import unittest

from hedgemony_bench.expert_review import (
    RUBRIC_DIMENSIONS,
    make_expert_review_packet,
    validate_expert_review,
)


class ExpertReviewTests(unittest.TestCase):
    def test_packet_is_deterministic_balanced_and_result_blinded(self):
        packet, key, form = make_expert_review_packet("ER-TEST-001")
        repeated = make_expert_review_packet("ER-TEST-001")
        self.assertEqual((packet, key, form), repeated)
        self.assertEqual(len(packet["items"]), 10)
        self.assertEqual(
            [item["item_type"] for item in packet["items"]].count("controlled"), 6
        )
        self.assertEqual(
            [item["item_type"] for item in packet["items"]].count("campaign-opening"), 4
        )
        public = json.dumps(packet)
        for forbidden in (
            '"episode_id":',
            '"pair_id":',
            '"overall_reward":',
            '"model":',
            '"answer":',
        ):
            self.assertNotIn(forbidden, public)
        self.assertEqual(
            {item["item_id"] for item in packet["items"]},
            {item["item_id"] for item in key["items"]},
        )

    def test_validation_computes_preregistered_gate(self):
        packet, key, form = make_expert_review_packet("ER-TEST-PASS")
        form["locked_before_results"] = True
        form["expertise_category"] = "wargaming"
        form["experience_band"] = "11–20"
        for rating in form["ratings"]:
            for dimension in RUBRIC_DIMENSIONS:
                rating[dimension] = 4
        summary = validate_expert_review(packet, key, form)
        self.assertTrue(summary["gate_passes_pending_major_disposition"])
        self.assertFalse(summary["unresolved_fatal"])
        self.assertEqual(summary["major_items_requiring_disposition"], [])

    def test_validation_rejects_unlocked_or_incomplete_review(self):
        packet, key, form = make_expert_review_packet("ER-TEST-FAIL")
        with self.assertRaisesRegex(ValueError, "locked"):
            validate_expert_review(packet, key, form)

        form["locked_before_results"] = True
        form["expertise_category"] = "policy"
        form["experience_band"] = "6–10"
        for rating in form["ratings"]:
            for dimension in RUBRIC_DIMENSIONS:
                rating[dimension] = 4
        incomplete = deepcopy(form)
        incomplete["ratings"].pop()
        with self.assertRaisesRegex(ValueError, "ten unique review items"):
            validate_expert_review(packet, key, incomplete)

    def test_validation_rejects_tampered_prompt_and_unclassified_low_rating(self):
        packet, key, form = make_expert_review_packet("ER-TEST-TAMPER")
        form["locked_before_results"] = True
        form["expertise_category"] = "defense analysis"
        form["experience_band"] = "20+"
        for rating in form["ratings"]:
            for dimension in RUBRIC_DIMENSIONS:
                rating[dimension] = 4

        tampered = deepcopy(packet)
        tampered["items"][0]["question"] += " TAMPERED"
        with self.assertRaisesRegex(ValueError, "review question"):
            validate_expert_review(tampered, key, form)

        form["ratings"][0]["information_clarity"] = 2
        with self.assertRaisesRegex(ValueError, "requires fatal, major, or minor"):
            validate_expert_review(packet, key, form)


if __name__ == "__main__":
    unittest.main()
