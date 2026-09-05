from pathlib import Path
import json
import unittest

from hedgemony_bench.release_audit import build_release_audit


PACKAGE_ROOT = Path(__file__).parents[1]


class ReleaseAuditTests(unittest.TestCase):
    def test_public_evidence_bundle_rebuilds_exactly(self):
        report = build_release_audit(PACKAGE_ROOT)
        recorded = json.loads((PACKAGE_ROOT / "RELEASE_AUDIT.json").read_text())
        self.assertEqual(report, recorded)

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
        construct = report["construct_v2_results_integrity"]
        self.assertTrue(construct["verified"])
        self.assertEqual(construct["planned_attempts"], 384)
        self.assertEqual(construct["accepted_attempts"], 308)
        self.assertEqual(
            construct["confirmatory_status"],
            "not-estimable-after-preregistered-operational-stop",
        )
        self.assertLess(construct["recorded_cost_usd"], 5)
        self.assertTrue(construct["raw_results_withheld"])
        mechanism = report["reasoning_mechanism_results_integrity"]
        self.assertTrue(mechanism["verified"])
        self.assertEqual(mechanism["planned_attempts"], 1728)
        self.assertEqual(mechanism["accepted_attempts"], 1728)
        self.assertLess(mechanism["recorded_cost_usd"], 15)
        self.assertTrue(mechanism["interface_control_gate"]["passed"])
        self.assertTrue(mechanism["raw_results_withheld"])
        self.assertAlmostEqual(
            mechanism["co_primary"][
                "full_coverage_reasoning_by_budget_interaction"
            ]["estimate"],
            0.7083333333333334,
        )
        self.assertAlmostEqual(
            mechanism["co_primary"][
                "strategy_minus_transcription_policy_at_8000"
            ]["estimate"],
            -0.9878866631014572,
        )


if __name__ == "__main__":
    unittest.main()
