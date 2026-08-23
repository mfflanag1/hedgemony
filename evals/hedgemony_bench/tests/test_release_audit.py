from pathlib import Path
import unittest

from hedgemony_bench.release_audit import build_release_audit


PACKAGE_ROOT = Path(__file__).parents[1]


class ReleaseAuditTests(unittest.TestCase):
    def test_public_evidence_bundle_rebuilds_exactly(self):
        report = build_release_audit(PACKAGE_ROOT)

        self.assertTrue(report["raw_run_integrity"]["verified"])
        self.assertEqual(report["raw_run_integrity"]["included_rows"], 2128)
        self.assertEqual(report["raw_run_integrity"]["score_rows_recomputed"], 2128)
        self.assertTrue(report["implementation_integrity"]["verified"])
        self.assertGreater(len(report["implementation_integrity"]["files"]), 20)
        self.assertEqual(report["zero_row_serving_failures"]["attempts"], 4)
        self.assertTrue(report["generated_analysis_integrity"]["verified"])
        self.assertTrue(report["frontier_heldout_results_integrity"]["verified"])
        self.assertEqual(
            report["frontier_heldout_results_integrity"]["rows_audited_from_private_receipt"],
            384,
        )


if __name__ == "__main__":
    unittest.main()
