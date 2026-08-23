import json
from pathlib import Path
import unittest

from hedgemony_bench.naming_audit import build_naming_audit


PACKAGE_ROOT = Path(__file__).parents[1]


class NamingAuditTests(unittest.TestCase):
    def test_public_naming_boundaries_pass_and_receipt_rebuilds(self):
        report = build_naming_audit(PACKAGE_ROOT)
        self.assertTrue(report["technical_audit_passed"])
        self.assertEqual(report["findings"], [])
        self.assertTrue(all(report["required_notices"].values()))
        recorded = json.loads((PACKAGE_ROOT / "NAMING_AUDIT.json").read_text())
        self.assertEqual(recorded, report)

    def test_public_brand_rename_closes_gate_without_claiming_clearance(self):
        report = build_naming_audit(PACKAGE_ROOT)
        self.assertEqual(report["decision"]["status"], "public-brand-renamed")
        self.assertEqual(report["decision"]["public_name"], "Strategic Hedge Bench")
        self.assertTrue(report["decision"]["public_brand_rename_complete"])
        self.assertFalse(report["decision"]["legal_clearance_asserted"])
        self.assertEqual(
            report["impact"]["legacy_brand"]["public_brand_copy"]["occurrences"],
            0,
        )
        self.assertGreater(report["impact"]["public_brand_copy"]["files"], 0)
        self.assertTrue(report["release_name_gate_closed"])
        self.assertEqual(
            report["decision"]["federal_registration_conclusion"], "not asserted"
        )


if __name__ == "__main__":
    unittest.main()
