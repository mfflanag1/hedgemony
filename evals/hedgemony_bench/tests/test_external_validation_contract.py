import json
from pathlib import Path
import unittest

from hedgemony_bench.external_validation_contract import (
    build_external_validation_contract,
)


PACKAGE_ROOT = Path(__file__).parents[1]


class ExternalValidationContractTests(unittest.TestCase):
    def test_contract_rebuilds_and_freezes_confirmatory_floors(self):
        report = build_external_validation_contract()
        recorded = json.loads(
            (PACKAGE_ROOT / "EXTERNAL_VALIDATION_CONTRACT.json").read_text()
        )
        self.assertEqual(recorded, report)
        self.assertEqual(report["status"], "frozen-uncollected")
        self.assertEqual(
            report["human_baseline"]["confirmatory_minimum_by_cohort"],
            {"generalist": 24, "domain-expert": 12},
        )
        self.assertFalse(report["human_baseline"]["operational_pilot_is_confirmatory"])
        self.assertEqual(report["practitioner_panel"]["minimum_unique_reviewers"], 2)
        self.assertFalse(
            report["practitioner_panel"]["one_favorable_review_can_close_gate"]
        )

    def test_operator_handoff_matches_confirmatory_contract(self):
        handoff = (PACKAGE_ROOT / "EXTERNAL_HANDOFF.md").read_text()
        self.assertIn("24-generalist/12-domain-expert", handoff)
        self.assertIn("six in each private assignment block", handoff)
        self.assertIn("three in each assignment block", handoff)
        self.assertIn("Two separately sampled, outcome-blinded", handoff)
        self.assertIn("operational pilot", handoff)
        self.assertIn("cannot support\nconfirmatory human claims", handoff)
        self.assertIn("human_baseline.py create-batch", handoff)
        self.assertIn("private-assignment-manifest.json", handoff)
        self.assertEqual(handoff.count("--governance /private/path/governance.json"), 2)
        self.assertNotIn("Recruit the five human-baseline participants", handoff)
        self.assertNotIn("One outcome-blinded wargaming", handoff)


if __name__ == "__main__":
    unittest.main()
