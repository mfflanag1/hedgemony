import json
from pathlib import Path
import subprocess
import sys
import unittest


PACKAGE_ROOT = Path(__file__).parents[1]


class OpenAIConstructV2ContractTests(unittest.TestCase):
    def test_contract_rebuilds_exactly(self):
        result = subprocess.run(
            [
                sys.executable,
                str(PACKAGE_ROOT / "scripts/freeze_openai_construct_v2.py"),
                "--check",
            ],
            cwd=PACKAGE_ROOT.parents[1],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_contract_is_repeated_matched_and_strictly_below_five_dollars(self):
        contract = json.loads(
            (PACKAGE_ROOT / "OPENAI_CONSTRUCT_V2_CONTRACT.json").read_text()
        )
        self.assertEqual(contract["status"], "frozen-unexecuted")
        self.assertEqual(contract["execution"]["total_attempts"], 384)
        self.assertLess(contract["cost_controls"]["total_worst_case_usd"], 5)
        self.assertEqual(contract["request_envelope"]["maximum_concurrency"], 1)
        self.assertEqual(contract["request_envelope"]["benchmark_retries"], 0)
        self.assertEqual(contract["request_envelope"]["client_transport_retries"], 0)
        self.assertEqual(
            {item["model"] for item in contract["models"]},
            {"gpt-5.6-terra", "gpt-5.6-luna"},
        )

    def test_serial_batches_cover_each_condition_once(self):
        contract = json.loads(
            (PACKAGE_ROOT / "OPENAI_CONSTRUCT_V2_CONTRACT.json").read_text()
        )
        batches = contract["execution"]["serial_order"]
        self.assertEqual([item["sequence"] for item in batches], list(range(1, 9)))
        for model in ("gpt-5.6-terra", "gpt-5.6-luna"):
            for prompt_condition in ("cued", "uncued"):
                selected = [
                    item
                    for item in batches
                    if item["model"] == model
                    and item["prompt_condition"] == prompt_condition
                ]
                self.assertEqual(
                    [(item["start_example"], item["examples"]) for item in selected],
                    [(0, 10), (10, 38)],
                )
                self.assertEqual(sum(item["attempts"] for item in selected), 96)


if __name__ == "__main__":
    unittest.main()
