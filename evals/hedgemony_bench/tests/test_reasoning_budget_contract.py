import json
from pathlib import Path
import subprocess
import sys
import unittest


PACKAGE_ROOT = Path(__file__).parents[1]


class ReasoningBudgetContractTests(unittest.TestCase):
    def test_contract_rebuilds_exactly(self):
        result = subprocess.run(
            [
                sys.executable,
                str(PACKAGE_ROOT / "scripts/freeze_reasoning_budget.py"),
                "--check",
            ],
            cwd=PACKAGE_ROOT.parents[1],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_factorial_and_cost_envelope_are_frozen(self):
        contract = json.loads(
            (PACKAGE_ROOT / "OPENAI_REASONING_BUDGET_CONTRACT.json").read_text()
        )
        self.assertEqual(contract["model"]["id"], "gpt-5.6-luna")
        self.assertEqual(contract["factorial"]["reasoning_effort"], ["low", "high"])
        self.assertEqual(
            contract["factorial"]["maximum_output_tokens"],
            [1000, 2000, 4000, 8000],
        )
        self.assertEqual(contract["factorial"]["rollouts_per_rendering"], 5)
        self.assertEqual(contract["factorial"]["total_attempts"], 1920)
        self.assertEqual(contract["cost_controls"]["raw_worst_case_usd"], 10.56)
        self.assertEqual(contract["cost_controls"]["preflight_ceiling_usd"], 13.2)
        self.assertEqual(
            contract["cost_controls"]["required_authorization_usd"], 15.0
        )
        self.assertFalse(
            contract["cost_controls"]["current_five_dollar_authorization_is_sufficient"]
        )

    def test_every_arm_has_one_failure_gate_and_one_remainder(self):
        contract = json.loads(
            (PACKAGE_ROOT / "OPENAI_REASONING_BUDGET_CONTRACT.json").read_text()
        )
        batches = contract["execution"]["serial_order"]
        self.assertEqual([item["sequence"] for item in batches], list(range(1, 17)))
        for effort in ("low", "high"):
            for output_tokens in (1000, 2000, 4000, 8000):
                selected = [
                    item
                    for item in batches
                    if item["reasoning_effort"] == effort
                    and item["maximum_output_tokens"] == output_tokens
                ]
                self.assertEqual(
                    [item["batch"] for item in selected],
                    ["failure-gate", "remainder"],
                )
                self.assertEqual(
                    [(item["start_example"], item["examples"]) for item in selected],
                    [(0, 4), (4, 44)],
                )
                self.assertEqual(sum(item["attempts"] for item in selected), 240)


if __name__ == "__main__":
    unittest.main()
