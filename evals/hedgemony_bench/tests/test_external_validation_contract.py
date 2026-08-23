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


if __name__ == "__main__":
    unittest.main()
