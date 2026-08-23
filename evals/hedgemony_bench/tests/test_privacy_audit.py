import json
from pathlib import Path
import unittest

from hedgemony_bench.privacy_audit import build_privacy_audit


PACKAGE_ROOT = Path(__file__).parents[1]


class PrivacyAuditTests(unittest.TestCase):
    def test_public_tree_passes_and_record_rebuilds_exactly(self):
        report = build_privacy_audit(PACKAGE_ROOT)
        self.assertTrue(report["passed"])
        self.assertEqual(report["findings"], [])
        recorded = json.loads((PACKAGE_ROOT / "PRIVACY_AUDIT.json").read_text())
        self.assertEqual(recorded, report)


if __name__ == "__main__":
    unittest.main()

