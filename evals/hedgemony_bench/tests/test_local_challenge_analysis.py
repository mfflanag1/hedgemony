import unittest

from hedgemony_bench.local_challenge import paired_prompt_ablation, validate_condition_rows


def synthetic_rows(condition: str, cue_bonus: float, trap_penalty: float):
    rows = []
    for cell_index in range(12):
        for label in ("named", "anonymized"):
            for frame in ("neutral", "salience_trap"):
                value = 0.5 + cue_bonus
                if frame == "salience_trap":
                    value += trap_penalty
                for rollout in range(3):
                    rows.append({
                        "reward": value,
                        "info": {
                            "pair_id": f"cell-{cell_index}",
                            "label_variant": label,
                            "frame_variant": frame,
                            "prompt_condition": condition,
                            "protocol_version": "construct-challenge-v1-static-adversaries",
                        },
                        "example_id": f"{cell_index}-{label}-{frame}-{rollout}",
                    })
    return rows


class LocalChallengeAnalysisTests(unittest.TestCase):
    def test_exact_design_validation(self):
        rows = synthetic_rows("cued", 0.1, -0.05)
        self.assertEqual(
            validate_condition_rows(rows, "cued"),
            {"rows": 144, "cells": 12, "renderings": 48},
        )

    def test_paired_difference_in_differences(self):
        result = paired_prompt_ablation(
            {
                "cued": synthetic_rows("cued", 0.1, -0.05),
                "uncued": synthetic_rows("uncued", 0.0, -0.20),
            },
            "reward",
            samples=200,
            seed=7,
        )
        self.assertAlmostEqual(result["uncued_minus_cued"]["estimate"], -0.175)
        self.assertAlmostEqual(result["trap_minus_neutral"]["cued"]["estimate"], -0.05)
        self.assertAlmostEqual(result["trap_minus_neutral"]["uncued"]["estimate"], -0.20)
        self.assertAlmostEqual(result["difference_in_differences"]["estimate"], -0.15)


if __name__ == "__main__":
    unittest.main()
