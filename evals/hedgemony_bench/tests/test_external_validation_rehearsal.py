import json
from pathlib import Path
import unittest

from hedgemony_bench.external_validation_rehearsal import (
    build_external_validation_rehearsal,
)


PACKAGE_ROOT = Path(__file__).parents[1]


class ExternalValidationRehearsalTests(unittest.TestCase):
    def test_rehearsal_rebuilds_exactly_and_exercises_real_gates(self):
        report = build_external_validation_rehearsal()
        self.assertTrue(report["rehearsal_passed"])
        self.assertTrue(report["human_pipeline"]["synthetic_target_gate_rehearsed"])
        self.assertTrue(report["human_pipeline"]["assignment_balance_rehearsed"])
        self.assertTrue(
            report["human_pipeline"]["ineligible_bundle_rejected_from_summary"]
        )
        self.assertTrue(
            report["practitioner_pipeline"]["panel_branch"][
                "practitioner_panel_gate_rehearsed"
            ]
        )
        self.assertTrue(
            report["practitioner_pipeline"]["fatal_issue_branch"][
                "author_disposition_cannot_close_gate"
            ]
        )
        recorded = json.loads(
            (PACKAGE_ROOT / "EXTERNAL_VALIDATION_REHEARSAL.json").read_text()
        )
        self.assertEqual(recorded, report)

    def test_synthetic_rehearsal_cannot_be_reported_as_external_evidence(self):
        report = build_external_validation_rehearsal()
        guardrails = report["evidence_guardrails"]
        self.assertEqual(report["status"], "synthetic-rehearsal-only")
        self.assertFalse(guardrails["human_baseline_evidence_collected"])
        self.assertFalse(guardrails["practitioner_evidence_collected"])
        self.assertFalse(guardrails["external_people_contacted"])
        self.assertFalse(guardrails["synthetic_scores_publishable_as_baseline"])
        self.assertFalse(guardrails["external_validation_gate_closed"])


if __name__ == "__main__":
    unittest.main()
