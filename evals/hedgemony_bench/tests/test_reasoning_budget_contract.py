import json
from collections import Counter
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import unittest


PACKAGE_ROOT = Path(__file__).parents[1]


class ReasoningBudgetContractTests(unittest.TestCase):
    @classmethod
    def contract(cls):
        return json.loads((PACKAGE_ROOT / "OPENAI_REASONING_BUDGET_CONTRACT.json").read_text())

    def test_contract_rebuilds_exactly_and_runner_is_dry(self):
        for script in ("freeze_reasoning_budget.py", "run_reasoning_budget.py"):
            command = [sys.executable, str(PACKAGE_ROOT / "scripts" / script)]
            if script.startswith("freeze"):
                command.append("--check")
            result = subprocess.run(
                command,
                cwd=PACKAGE_ROOT.parents[1],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("DRY RUN ONLY", result.stdout)
        self.assertIn('"paid_calls_made": false', result.stdout)

    def test_three_mode_factorial_and_cost_envelope(self):
        contract = self.contract()
        self.assertEqual(contract["schema_version"], "hedgemony-openai-reasoning-mechanism-contract-v2")
        self.assertEqual(contract["model"]["id"], "gpt-5.6-luna")
        self.assertEqual(contract["factorial"]["task_mode"], ["full", "strategy_only", "transcription_control"])
        self.assertEqual(contract["factorial"]["reasoning_effort"], ["low", "high"])
        self.assertEqual(contract["factorial"]["maximum_output_tokens"], [1000, 2000, 4000, 8000])
        self.assertEqual(contract["factorial"]["rollouts_per_rendering"], 3)
        self.assertEqual(contract["factorial"]["attempts_per_arm"], 72)
        self.assertEqual(contract["factorial"]["total_attempts"], 1728)
        self.assertEqual(contract["cost_controls"]["raw_worst_case_usd"], 9.504)
        self.assertEqual(contract["cost_controls"]["preflight_ceiling_usd"], 11.88)
        self.assertEqual(contract["cost_controls"]["hard_authorization_usd"], 15.0)

    def test_schedule_is_complete_paired_and_position_balanced(self):
        schedule = self.contract()["execution"]["request_schedule"]
        self.assertEqual([row["sequence"] for row in schedule], list(range(1, 1729)))
        blocks = Counter(row["block_index"] for row in schedule)
        self.assertEqual(set(blocks.values()), {24})
        arms = Counter((row["task_mode"], row["reasoning_effort"], row["maximum_output_tokens"]) for row in schedule)
        self.assertEqual(len(arms), 24)
        self.assertEqual(set(arms.values()), {72})
        positions = Counter((row["task_mode"], row["reasoning_effort"], row["maximum_output_tokens"], row["position_in_block"]) for row in schedule)
        self.assertEqual(len(positions), 24 * 24)
        self.assertEqual(set(positions.values()), {3})

    def test_task_receipts_and_superseded_contract_are_sealed(self):
        contract = self.contract()
        receipts = contract["suite"]["task_receipts"]
        self.assertEqual(set(receipts), {"full", "strategy_only", "transcription_control"})
        self.assertEqual({item["renderings"] for item in receipts.values()}, {24})
        self.assertEqual({item["cells"] for item in receipts.values()}, {12})
        self.assertTrue(all(item["maximum_utf8_bytes_plus_chat_framing"] <= 5000 for item in receipts.values()))
        old = PACKAGE_ROOT / contract["supersedes"]["path"]
        self.assertEqual(sha256(old.read_bytes()).hexdigest(), contract["supersedes"]["sha256"])
        self.assertEqual(contract["supersedes"]["executed_attempts"], 0)

    def test_analysis_and_telemetry_are_prospectively_frozen(self):
        contract = self.contract()
        self.assertEqual(len(contract["estimands"]["co_primary"]), 2)
        self.assertIn("Holm", contract["estimands"]["testing"])
        self.assertIn("request_id", contract["telemetry"]["response_fields"])
        self.assertIn("reasoning_tokens", contract["telemetry"]["usage_fields"])
        for key in ("module", "finalizer"):
            path = PACKAGE_ROOT / contract["analysis_protocol"][key]
            self.assertEqual(
                sha256(path.read_bytes()).hexdigest(),
                contract["analysis_protocol"][f"{key}_sha256"],
            )


if __name__ == "__main__":
    unittest.main()
