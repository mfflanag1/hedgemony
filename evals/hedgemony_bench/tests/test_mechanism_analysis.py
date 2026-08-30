import json
import unittest

from hedgemony_bench.hedgemony_bench import build_dataset, mechanism_target
from hedgemony_bench.mechanism_analysis import (
    failure_category,
    holm_adjust,
    paired_contrast,
    recompute_row,
    validate_complete_grid,
)


def telemetry(output_tokens=20, finish_reason="stop", error=None):
    return {
        "request_started_at_utc": "2026-08-23T00:00:00+00:00",
        "latency_ms": 1.0,
        "http_status": 200 if error is None else None,
        "request_id": "req_test",
        "response_id": "chatcmpl_test",
        "response_model": "gpt-5.6-luna",
        "system_fingerprint": "fp_test",
        "service_tier": "default",
        "finish_reason": finish_reason,
        "usage": {
            "input_tokens": 100,
            "output_tokens": output_tokens,
            "total_tokens": 120,
            "reasoning_tokens": 5,
            "cached_input_tokens": 0,
            "accepted_prediction_tokens": None,
            "rejected_prediction_tokens": None,
        },
        "error": error,
        "raw_response_sha256": "0" * 64,
    }


class MechanismAnalysisTests(unittest.TestCase):
    def base_row(self, content=""):
        task = dict(next(iter(build_dataset(
            suite="challenge_v2", prompt_condition="cued", task_mode="full", rendering_subset="neutral_pair"
        ))))
        return {
            "completion": [{"role": "assistant", "content": content}],
            "answer": task["answer"],
            "info": {**task["info"], "task_mode": "full", "reasoning_effort": "low", "maximum_output_tokens": 1000},
            "error": None,
            "telemetry": telemetry(),
        }

    def test_failure_categories_separate_interface_and_strategy(self):
        row = recompute_row(self.base_row())
        self.assertEqual(row["failure_category"], "empty_success_response")
        limited = self.base_row()
        limited["telemetry"] = telemetry(output_tokens=1000, finish_reason="length")
        self.assertEqual(recompute_row(limited)["failure_category"], "output_limit_without_final_answer")
        task = json.loads(row["answer"])
        exact = self.base_row(json.dumps(mechanism_target(task)))
        self.assertEqual(recompute_row(exact)["failure_category"], "oracle_legal_success")

    def test_holm_adjustment_is_monotone(self):
        self.assertEqual(holm_adjust({"a": 0.01, "b": 0.04}), {"a": 0.02, "b": 0.04})

    def test_paired_contrast_uses_exact_cell_sign_flip(self):
        rows = {"treated": [], "control": []}
        for cell in range(12):
            for rendering in range(2):
                for rollout in range(3):
                    for arm, value in (("treated", 1.0), ("control", 0.0)):
                        rows[arm].append({
                            "reward": value,
                            "info": {"pair_id": f"c{cell}", "episode_id": f"c{cell}-r{rendering}"},
                        })
        result = paired_contrast(rows, {"treated": 1.0, "control": -1.0}, "reward", seed=1, samples=100)
        self.assertEqual(result["estimate"], 1.0)
        self.assertEqual(result["randomization_draws"], 4096)
        self.assertAlmostEqual(result["exact_cell_sign_flip_p"], 2 / 4096)

    def test_grid_validator_requires_all_1728_rows(self):
        rows = []
        tasks = [dict(row) for row in build_dataset(
            suite="challenge_v2", prompt_condition="cued", task_mode="full", rendering_subset="neutral_pair"
        )]
        for mode in ("full", "strategy_only", "transcription_control"):
            for effort in ("low", "high"):
                for budget in (1000, 2000, 4000, 8000):
                    for task in tasks:
                        for _ in range(3):
                            rows.append({"info": {**task["info"], "task_mode": mode, "reasoning_effort": effort, "maximum_output_tokens": budget}})
        validate_complete_grid(rows)


if __name__ == "__main__":
    unittest.main()
