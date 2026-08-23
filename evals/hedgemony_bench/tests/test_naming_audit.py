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

    def test_owner_gate_cannot_be_mistaken_for_clearance(self):
        report = build_naming_audit(PACKAGE_ROOT)
        self.assertEqual(report["decision"]["status"], "owner-decision-pending")
        self.assertFalse(report["decision"]["release_name_cleared"])
        self.assertFalse(report["release_name_gate_closed"])
        self.assertEqual(
            report["decision"]["federal_registration_conclusion"], "not asserted"
        )


if __name__ == "__main__":
    unittest.main()
