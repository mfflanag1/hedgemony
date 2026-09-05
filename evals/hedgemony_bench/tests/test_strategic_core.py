import unittest

from hedgemony_bench.heldout import SAMPLE_CORE_SEEDS
from hedgemony_bench.strategic_core import (
    MAX_STATIC_POLICY_SCORE,
    STRATEGIC_CORE_PROTOCOL,
    build_strategic_cell,
    cell_quality,
    passes_quality_gate,
    quality_receipt,
    strategic_cell_variants,
)


class StrategicCoreTests(unittest.TestCase):
    def test_protocol_constant_is_versioned(self):
        self.assertEqual(STRATEGIC_CORE_PROTOCOL, "strategic-core-v3-discriminating")
        scenario = build_strategic_cell(SAMPLE_CORE_SEEDS[0])
        self.assertEqual(
            {action["category"] for action in scenario["actions"]},
            {"posture", "force management", "development", "employment"},
        )

    def test_public_samples_pass_every_quality_gate(self):
        scenarios = [build_strategic_cell(seed) for seed in SAMPLE_CORE_SEEDS]
        receipt = quality_receipt(scenarios)
        self.assertTrue(receipt["all_cells_pass"])
        self.assertLessEqual(
            receipt["observed"]["maximum_static_policy_score"],
            MAX_STATIC_POLICY_SCORE,
        )
        self.assertTrue(all(passes_quality_gate(scenario) for scenario in scenarios))

    def test_static_adversaries_remain_separated_from_oracle(self):
        for seed in SAMPLE_CORE_SEEDS:
            quality = cell_quality(build_strategic_cell(seed))
            self.assertLessEqual(
                quality["max_static_policy_score"], MAX_STATIC_POLICY_SCORE
            )

    def test_four_renderings_preserve_decision_structure(self):
        variants = strategic_cell_variants((SAMPLE_CORE_SEEDS[0],))
        self.assertEqual(len(variants), 4)
        fingerprints = {
            cell_quality(scenario)["structural_fingerprint"]
            for scenario in variants
        }
        self.assertEqual(len(fingerprints), 1)


if __name__ == "__main__":
    unittest.main()
