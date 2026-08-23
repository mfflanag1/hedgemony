import json
from pathlib import Path
import unittest

from hedgemony_bench.construct_challenges_v2 import (
    CONSTRUCT_CHALLENGE_V2_PROTOCOL,
    CONSTRUCT_CHALLENGE_V2_SEEDS,
    REJECTED_PAIR_BLIND_V2_SEEDS,
    audit_rejected_pair_blind_v2_draft,
    build_construct_challenge_v2_cell,
    build_construct_v2_commitment,
    construct_challenge_v2_receipt,
    find_challenge_v2_seeds,
    passes_challenge_v2_gate,
)
from hedgemony_bench.decision_cells import structural_fingerprint
from hedgemony_bench.hedgemony_bench import build_dataset, render_question
from hedgemony_bench.scoring import expected_loss, world_loss


PACKAGE_ROOT = Path(__file__).parents[1]


class ConstructChallengeV2Tests(unittest.TestCase):
    def test_joint_effect_changes_loss_only_when_all_requirements_are_selected(self):
        scenario = build_construct_challenge_v2_cell(CONSTRUCT_CHALLENGE_V2_SEEDS[0])
        effect = scenario["joint_effects"][0]
        world = max(scenario["worlds"], key=lambda item: len(item["executes"]))
        first = [effect["requires"][0]]
        both = list(effect["requires"])
        without_joint = dict(scenario)
        without_joint["joint_effects"] = []
        self.assertEqual(
            world_loss(scenario, world, first),
            world_loss(without_joint, world, first),
        )
        self.assertLessEqual(
            world_loss(scenario, world, both),
            world_loss(without_joint, world, both),
        )

    def test_all_v2_cells_pass_fourteen_shortcut_gates(self):
        self.assertEqual(len(CONSTRUCT_CHALLENGE_V2_SEEDS), 12)
        scenarios = [
            build_construct_challenge_v2_cell(seed)
            for seed in CONSTRUCT_CHALLENGE_V2_SEEDS
        ]
        self.assertTrue(all(passes_challenge_v2_gate(item) for item in scenarios))
        receipt = construct_challenge_v2_receipt()
        self.assertTrue(receipt["all_cells_pass"])
        self.assertEqual(len(receipt["observed"]["mean_shortcut_policy_scores"]), 14)
        self.assertGreaterEqual(
            receipt["observed"]["minimum_distinct_shortcut_portfolios"], 4
        )
        self.assertTrue(receipt["observed"]["all_joint_effects_affordable"])
        self.assertLessEqual(
            receipt["observed"]["maximum_shortcut_policy_score"], 0.75
        )

    def test_frozen_seeds_are_first_twelve_passing_the_published_search(self):
        self.assertEqual(find_challenge_v2_seeds(), CONSTRUCT_CHALLENGE_V2_SEEDS)

    def test_pair_aware_adversary_rejects_the_earlier_v2_draft(self):
        audit = audit_rejected_pair_blind_v2_draft()
        self.assertEqual(audit["seeds"], list(REJECTED_PAIR_BLIND_V2_SEEDS))
        self.assertGreater(audit["mean_best_joint_pair_score"], 0.80)
        self.assertEqual(audit["oracle_hits"], 6)
        self.assertTrue(
            any(
                not passes_challenge_v2_gate(
                    build_construct_challenge_v2_cell(seed)
                )
                for seed in REJECTED_PAIR_BLIND_V2_SEEDS
            )
        )

    def test_v2_suite_is_four_way_matched_and_discloses_interactions(self):
        rows = list(build_dataset(suite="challenge_v2"))
        self.assertEqual(len(rows), 48)
        self.assertEqual(
            {row["info"]["protocol_version"] for row in rows},
            {CONSTRUCT_CHALLENGE_V2_PROTOCOL},
        )
        by_pair = {}
        for row in rows:
            by_pair.setdefault(row["info"]["pair_id"], []).append(row)
            self.assertIn("PORTFOLIO INTERACTIONS", row["question"])
            self.assertIn("requires", row["question"])
        self.assertEqual(len(by_pair), 12)
        for pair_rows in by_pair.values():
            answers = [json.loads(row["answer"]) for row in pair_rows]
            self.assertEqual(
                {structural_fingerprint(answer) for answer in answers},
                {structural_fingerprint(answers[0])},
            )

    def test_v2_batch_slices_reconstruct_the_frozen_suite(self):
        complete = list(build_dataset(suite="challenge_v2"))
        first = list(
            build_dataset(suite="challenge_v2", start_example=0, max_examples=10)
        )
        remainder = list(
            build_dataset(suite="challenge_v2", start_example=10, max_examples=38)
        )
        self.assertEqual(
            [row["info"]["episode_id"] for row in first + remainder],
            [row["info"]["episode_id"] for row in complete],
        )
        with self.assertRaises(ValueError):
            build_dataset(suite="challenge_v2", start_example=-1)

    def test_joint_effects_enter_expected_loss_and_prompt(self):
        scenario = build_construct_challenge_v2_cell(CONSTRUCT_CHALLENGE_V2_SEEDS[1])
        effect = scenario["joint_effects"][0]
        both = effect["requires"]
        without_joint = dict(scenario)
        without_joint["joint_effects"] = []
        self.assertNotEqual(
            expected_loss(scenario, both), expected_loss(without_joint, both)
        )
        question = render_question(scenario)
        self.assertIn(effect["id"], question)
        self.assertIn(" + ".join(effect["requires"]), question)

    def test_v2_commitment_rebuilds_exactly(self):
        frozen = json.loads(
            (PACKAGE_ROOT / "CONSTRUCT_VALIDITY_V2_COMMITMENT.json").read_text()
        )
        self.assertEqual(frozen, build_construct_v2_commitment())
        self.assertGreater(
            frozen["v1_posthoc_shortcut_audit"]["mean_policy_scores"][
                "marginal_gain"
            ],
            0.95,
        )


if __name__ == "__main__":
    unittest.main()
