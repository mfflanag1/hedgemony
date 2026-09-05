import unittest

import json
from pathlib import Path

from hedgemony_bench.frontier_results import (
    _bootstrap_mean_interval,
    public_receipt,
    render_frontier_markdown,
)


ROOT = Path(__file__).parents[1]


class FrontierResultsTests(unittest.TestCase):
    def test_cluster_bootstrap_is_deterministic(self):
        values = [0.2, 0.4, 0.8]
        self.assertEqual(
            _bootstrap_mean_interval(values),
            _bootstrap_mean_interval(values),
        )

    def test_constant_cluster_interval_is_exact(self):
        self.assertEqual(_bootstrap_mean_interval([0.5] * 24), [0.5, 0.5])

    def test_public_frontier_artifacts_are_consistent(self):
        result_dir = ROOT / "results/frontier-openai-heldout-v2"
        summary = json.loads((result_dir / "summary.json").read_text())
        receipt = json.loads(
            (ROOT / "outputs/FRONTIER_HELDOUT_RUN_RECEIPT.json").read_text()
        )
        self.assertEqual(receipt, public_receipt(summary))
        self.assertEqual(
            (result_dir / "summary.md").read_text(),
            render_frontier_markdown(summary),
        )
        self.assertEqual(summary["integrity"]["rows_verified"], 384)


if __name__ == "__main__":
    unittest.main()
