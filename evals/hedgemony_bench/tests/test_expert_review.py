from copy import deepcopy
import json
import unittest

from hedgemony_bench.expert_review import (
    RUBRIC_DIMENSIONS,
    finalize_expert_panel,
    finalize_expert_review,
    make_expert_disposition_template,
    make_expert_review_packet,
    validate_expert_review,
)


class ExpertReviewTests(unittest.TestCase):
    GOVERNANCE_HASH = "b" * 64

    def _complete_form(self, form, value=4, expertise="wargaming"):
        form["consent_to_participate_and_publish_deidentified_review"] = True
        form["locked_before_results"] = True
        form["expertise_category"] = expertise
        form["experience_band"] = "11–20"
        form["conflict_category"] = "none"
        for name in form["cross_cutting"]:
            form["cross_cutting"][name] = "No issue identified in this synthetic test."
        for rating in form["ratings"]:
            for dimension in RUBRIC_DIMENSIONS:
                rating[dimension] = value
        return form

    def test_packet_is_deterministic_balanced_and_result_blinded(self):
        packet, key, form = make_expert_review_packet(
            "ER-TEST-001", self.GOVERNANCE_HASH
        )
        repeated = make_expert_review_packet("ER-TEST-001", self.GOVERNANCE_HASH)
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
        packet, key, form = make_expert_review_packet(
            "ER-TEST-PASS", self.GOVERNANCE_HASH
        )
        self._complete_form(form)
        summary = validate_expert_review(packet, key, form)
        self.assertTrue(summary["gate_passes_pending_major_disposition"])
        self.assertFalse(summary["unresolved_fatal"])
        self.assertEqual(summary["major_items_requiring_disposition"], [])

    def test_validation_rejects_unlocked_or_incomplete_review(self):
        packet, key, form = make_expert_review_packet(
            "ER-TEST-FAIL", self.GOVERNANCE_HASH
        )
        with self.assertRaisesRegex(ValueError, "locked"):
            validate_expert_review(packet, key, form)

        self._complete_form(form)
        incomplete = deepcopy(form)
        incomplete["ratings"].pop()
        with self.assertRaisesRegex(ValueError, "ten unique review items"):
            validate_expert_review(packet, key, incomplete)

    def test_validation_rejects_tampered_prompt_and_unclassified_low_rating(self):
        packet, key, form = make_expert_review_packet(
            "ER-TEST-TAMPER", self.GOVERNANCE_HASH
        )
        self._complete_form(form)

        tampered = deepcopy(packet)
        tampered["items"][0]["question"] += " TAMPERED"
        with self.assertRaisesRegex(ValueError, "review question"):
            validate_expert_review(tampered, key, form)

        form["ratings"][0]["information_clarity"] = 2
        with self.assertRaisesRegex(ValueError, "requires fatal, major, or minor"):
            validate_expert_review(packet, key, form)

        form["ratings"][0]["severity_if_below_3"] = "major"
        with self.assertRaisesRegex(ValueError, "substantive comment"):
            validate_expert_review(packet, key, form)

    def test_validation_requires_coarse_conflict_and_cross_cutting_responses(self):
        packet, key, form = make_expert_review_packet(
            "ER-TEST-ATTEST", self.GOVERNANCE_HASH
        )
        self._complete_form(form)
        form["conflict_category"] = "I worked for a named organization"
        with self.assertRaisesRegex(ValueError, "unsupported conflict_category"):
            validate_expert_review(packet, key, form)
        form["conflict_category"] = "none"
        form["cross_cutting"]["highest_priority_change"] = ""
        with self.assertRaisesRegex(ValueError, "cross-cutting response"):
            validate_expert_review(packet, key, form)

    def test_major_issue_requires_bound_disposition_before_gate_closes(self):
        packet, key, form = make_expert_review_packet(
            "ER-TEST-DISPOSITION", self.GOVERNANCE_HASH
        )
        self._complete_form(form, value=5)
        form["ratings"][0]["information_clarity"] = 2
        form["ratings"][0]["severity_if_below_3"] = "major"
        form["ratings"][0]["comment"] = "The budget instruction is ambiguous."
        summary = validate_expert_review(packet, key, form)
        self.assertTrue(summary["numeric_gate_passes"])
        self.assertEqual(len(summary["major_items_requiring_disposition"]), 1)

        disposition = make_expert_disposition_template(summary)
        disposition["change_log_ready_for_publication"] = True
        disposition["dispositions"][0].update(
            {
                "decision": "fixed",
                "rationale": "Clarified the instruction without changing task quantities.",
                "change_reference": "commit:test-fixture",
                "reviewer_followup_confirmed": True,
            }
        )
        final = finalize_expert_review(summary, disposition)
        self.assertTrue(final["external_review_gate_closed"])

        tampered = deepcopy(disposition)
        tampered["review_summary_sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "locked review summary"):
            finalize_expert_review(summary, tampered)

    def test_fatal_issue_requires_a_new_blinded_review(self):
        packet, key, form = make_expert_review_packet(
            "ER-TEST-FATAL", self.GOVERNANCE_HASH
        )
        self._complete_form(form, value=5)
        form["ratings"][0]["scoring_alignment"] = 1
        form["ratings"][0]["severity_if_below_3"] = "fatal"
        form["ratings"][0]["comment"] = "The score rewards the wrong strategic action."
        summary = validate_expert_review(packet, key, form)
        disposition = make_expert_disposition_template(summary)
        disposition["change_log_ready_for_publication"] = True
        final = finalize_expert_review(summary, disposition)
        self.assertFalse(final["external_review_gate_closed"])
        self.assertEqual(len(final["fatal_items_requiring_new_blinded_review"]), 1)

    def test_two_reviewer_conflict_free_complementary_panel_gate(self):
        finals = []
        for code, expertise in (("ER-PANEL-1", "wargaming"), ("ER-PANEL-2", "policy")):
            packet, key, form = make_expert_review_packet(code, self.GOVERNANCE_HASH)
            self._complete_form(form, expertise=expertise)
            summary = validate_expert_review(packet, key, form)
            disposition = make_expert_disposition_template(summary)
            disposition["change_log_ready_for_publication"] = True
            finals.append(finalize_expert_review(summary, disposition))
        panel = finalize_expert_panel(finals)
        self.assertTrue(panel["practitioner_panel_gate_closed"])
        self.assertEqual(panel["reviewer_count"], 2)
        self.assertTrue(all(panel["expertise_coverage"].values()))

        same_expertise = deepcopy(finals[1])
        same_expertise["expertise_category"] = "wargaming"
        incomplete_panel = finalize_expert_panel([finals[0], same_expertise])
        self.assertFalse(incomplete_panel["practitioner_panel_gate_closed"])

        conflicted = deepcopy(finals[1])
        conflicted["conflict_category"] = "prior project involvement"
        conflicted_panel = finalize_expert_panel([finals[0], conflicted])
        self.assertFalse(conflicted_panel["practitioner_panel_gate_closed"])

        with self.assertRaisesRegex(ValueError, "duplicate reviewer"):
            finalize_expert_panel([finals[0], finals[0]])


if __name__ == "__main__":
    unittest.main()
