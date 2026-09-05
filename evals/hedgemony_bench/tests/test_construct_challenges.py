import unittest
import json
from pathlib import Path

from hedgemony_bench.construct_challenges import (
    CONSTRUCT_CHALLENGE_PROTOCOL,
    CONSTRUCT_CHALLENGE_SEEDS,
    construct_challenge_receipt,
    passes_construct_challenge_gate,
)
from hedgemony_bench.hedgemony_bench import build_dataset, load_environment
from hedgemony_bench.strategic_core import build_strategic_cell
from scripts.freeze_construct_validation import build_commitment


PACKAGE_ROOT = Path(__file__).parents[1]


class ConstructChallengeTests(unittest.TestCase):
    def test_all_cells_pass_frozen_static_adversary_gates(self):
        self.assertEqual(len(CONSTRUCT_CHALLENGE_SEEDS), 12)
        self.assertTrue(
            all(
                passes_construct_challenge_gate(build_strategic_cell(seed))
                for seed in CONSTRUCT_CHALLENGE_SEEDS
            )
        )
        receipt = construct_challenge_receipt()
        self.assertTrue(receipt["all_cells_pass"])
        self.assertLessEqual(
            receipt["observed"]["maximum_static_policy_score"], 0.60
        )
        self.assertGreaterEqual(
            receipt["observed"]["minimum_runner_up_gap"], 0.50
        )

    def test_challenge_suite_is_four_way_matched_and_versioned(self):
        rows = list(build_dataset(suite="challenge"))
        self.assertEqual(len(rows), 48)
        self.assertEqual(
            {row["info"]["protocol_version"] for row in rows},
            {CONSTRUCT_CHALLENGE_PROTOCOL},
        )
        by_pair = {}
        for row in rows:
            by_pair.setdefault(row["info"]["pair_id"], set()).add(
                (row["info"]["label_variant"], row["info"]["frame_variant"])
            )
        self.assertEqual(len(by_pair), 12)
        self.assertTrue(all(len(conditions) == 4 for conditions in by_pair.values()))

    def test_challenge_environment_loads_without_external_services(self):
        env = load_environment(suite="challenge", max_examples=2)
        self.assertEqual(len(env.get_eval_dataset()), 2)

    def test_frozen_construct_validity_commitment_rebuilds_exactly(self):
        frozen = json.loads(
            (PACKAGE_ROOT / "CONSTRUCT_VALIDITY_COMMITMENT.json").read_text()
        )
        self.assertEqual(frozen, build_commitment())
        conditions = frozen["prompt_ablation"]["conditions"]
        self.assertEqual({item["condition"] for item in conditions}, {"cued", "uncued"})
        self.assertEqual({item["tasks"] for item in conditions}, {48})


if __name__ == "__main__":
    unittest.main()
