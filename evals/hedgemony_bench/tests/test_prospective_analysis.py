import json
from pathlib import Path
import tempfile
import unittest

from hedgemony_bench.hedgemony_bench import build_dataset
from hedgemony_bench.prospective_analysis import (
    paired_hierarchical_contrast,
    recompute_rows,
    registry_from_progress,
    validate_balanced_grid,
)


LABELS = ("named", "anonymized")
FRAMES = ("neutral", "salience_trap")


def synthetic_grid(
    value: float,
    *,
    rollouts: int,
    prompt_condition: str = "cued",
    protocol: str = "construct-challenge-v1-static-adversaries",
):
    rows = []
    for cell in range(12):
        for label in LABELS:
            for frame in FRAMES:
                for _rollout in range(rollouts):
                    rows.append(
                        {
                            "completion": [{"role": "assistant", "content": "{}"}],
                            "error": None,
                            "reward": value,
                            "info": {
                                "pair_id": f"cell-{cell}",
                                "label_variant": label,
                                "frame_variant": frame,
                                "prompt_condition": prompt_condition,
                                "protocol_version": protocol,
                            },
                        }
                    )
    return rows


class ProspectiveAnalysisTests(unittest.TestCase):
    def test_grid_validator_requires_all_cells_renderings_and_rollouts(self):
        rows = synthetic_grid(0.5, rollouts=5)
        self.assertEqual(
            validate_balanced_grid(
                rows,
                rollouts=5,
                protocol="construct-challenge-v1-static-adversaries",
                prompt_condition="cued",
            ),
            {"cells": 12, "renderings": 48, "rows": 240},
        )
        with self.assertRaises(AssertionError):
            validate_balanced_grid(
                rows[:-1],
                rollouts=5,
                protocol="construct-challenge-v1-static-adversaries",
                prompt_condition="cued",
            )

    def test_paired_bootstrap_recovers_frozen_factorial_interaction(self):
        arms = {
            ("high", 8000): synthetic_grid(0.8, rollouts=5),
            ("low", 8000): synthetic_grid(0.4, rollouts=5),
            ("high", 1000): synthetic_grid(0.3, rollouts=5),
            ("low", 1000): synthetic_grid(0.2, rollouts=5),
        }
        result = paired_hierarchical_contrast(
            arms,
            {
                ("high", 8000): 1,
                ("low", 8000): -1,
                ("high", 1000): -1,
                ("low", 1000): 1,
            },
            "reward",
            samples=200,
        )
        self.assertAlmostEqual(result["estimate"], 0.3)
        self.assertAlmostEqual(result["ci95"][0], 0.3)
        self.assertAlmostEqual(result["ci95"][1], 0.3)

    def test_independent_rescoring_rejects_stored_metric_tampering(self):
        dataset_row = dict(build_dataset(suite="challenge", max_examples=1)[0])
        scenario = json.loads(dataset_row["answer"])
        completion = [
            {
                "role": "assistant",
                "content": json.dumps(
                    {
                        "forecasts": {
                            signal["id"]: signal["posterior"]
                            for signal in scenario["signals"]
                        },
                        "actions": [],
                        "reserve_rp": scenario["budget_rp"],
                    }
                ),
            }
        ]
        row = {**dataset_row, "completion": completion}
        verified = recompute_rows([row])[0]
        self.assertGreater(verified["reward"], 0)
        with self.assertRaises(AssertionError):
            recompute_rows([{**row, "reward": 0.123456789}])

    def test_registry_rejects_progress_or_runtime_drift(self):
        dataset_row = dict(build_dataset(suite="challenge", max_examples=1)[0])
        scenario = json.loads(dataset_row["answer"])
        dataset_row["completion"] = [
            {
                "role": "assistant",
                "content": json.dumps(
                    {
                        "forecasts": {
                            signal["id"]: signal["posterior"]
                            for signal in scenario["signals"]
                        },
                        "actions": [],
                        "reserve_rp": scenario["budget_rp"],
                    }
                ),
            }
        ]
        frozen_batch = {
            "sequence": 1,
            "reasoning_effort": "low",
            "maximum_output_tokens": 1000,
            "start_example": 0,
            "examples": 1,
            "attempts": 1,
        }
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory) / "repo"
            package = repo / "evals/hedgemony_bench"
            result = package / "outputs/evals/model/run1"
            result.mkdir(parents=True)
            (result / "metadata.json").write_text(
                json.dumps(
                    {
                        "model": "gpt-5.6-luna",
                        "env_args": {
                            "suite": "challenge",
                            "prompt_condition": "cued",
                            "start_example": 0,
                        },
                        "sampling_args": {
                            "reasoning_effort": "low",
                            "max_tokens": 1000,
                        },
                    }
                )
            )
            (result / "results.jsonl").write_text(json.dumps(dataset_row) + "\n")
            contract_path = package / "contract.json"
            contract_path.write_text(
                json.dumps(
                    {
                        "schema_version": "hedgemony-openai-reasoning-budget-contract-v1",
                        "contract_root_sha256": "root",
                        "model": {"id": "gpt-5.6-luna"},
                        "suite": {"name": "challenge", "prompt_condition": "cued"},
                        "execution": {"serial_order": [frozen_batch]},
                    }
                )
            )
            progress = {
                "contract_root_sha256": "root",
                "accepted_batches": [
                    {
                        **frozen_batch,
                        "path": "evals/hedgemony_bench/outputs/evals/model/run1",
                    }
                ],
                "stopped_arms": [],
                "recorded_cost_usd": 0.01,
            }
            progress_path = package / "progress.json"
            progress_path.write_text(json.dumps(progress))
            registry = registry_from_progress(
                package,
                progress_path=progress_path,
                contract_path=contract_path,
            )
            self.assertEqual(len(registry["accepted_batches"]), 1)
            progress["accepted_batches"][0]["maximum_output_tokens"] = 2000
            progress_path.write_text(json.dumps(progress))
            with self.assertRaises(AssertionError):
                registry_from_progress(
                    package,
                    progress_path=progress_path,
                    contract_path=contract_path,
                )


if __name__ == "__main__":
    unittest.main()
