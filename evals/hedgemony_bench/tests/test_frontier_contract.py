import json
from pathlib import Path
import unittest

from scripts.run_openai_heldout import render_runtime_config, sequential_configs

ROOT = Path(__file__).resolve().parents[1]


class FrontierContractTests(unittest.TestCase):
    def test_contract_is_frozen_below_budget(self):
        contract = json.loads((ROOT / "OPENAI_HELDOUT_V2_CONTRACT.json").read_text())
        self.assertEqual(
            contract["status"], "executed-audited-with-documented-deviation"
        )
        self.assertEqual(contract["request_envelope"]["total_requests"], 384)
        self.assertEqual(
            {item["model"] for item in contract["conditions"]},
            {"gpt-5.6-terra", "gpt-5.6-luna"},
        )
        self.assertEqual(
            {item["reasoning_effort"] for item in contract["conditions"]},
            {"high", "low"},
        )
        self.assertLess(contract["cost_controls"]["preflight_ceiling_usd"], 25)
        self.assertEqual(contract["execution_receipt"]["successful_rows"], 384)

    def test_template_has_four_bounded_conditions_and_no_secret(self):
        text = (ROOT / "configs/frontier-openai-heldout-v2.toml").read_text()
        self.assertEqual(text.count("[[eval]]"), 4)
        self.assertIn("max_retries = 0", text)
        self.assertIn("max_concurrent = 1", text)
        self.assertIn("max_tokens = 4000", text)
        self.assertNotIn("sk-", text)

    def test_runtime_template_matches_machine_contract(self):
        contract = json.loads((ROOT / "OPENAI_HELDOUT_V2_CONTRACT.json").read_text())
        rendered = render_runtime_config(Path("/private/heldout-v2"), contract)
        self.assertIn("/private/heldout-v2", rendered)

    def test_runtime_executes_conditions_sequentially(self):
        contract = json.loads((ROOT / "OPENAI_HELDOUT_V2_CONTRACT.json").read_text())
        rendered = render_runtime_config(Path("/private/heldout-v2"), contract)
        configs = sequential_configs(rendered)
        self.assertEqual(len(configs), 4)
        self.assertTrue(all(config.count("[[eval]]") == 1 for _, _, config in configs))


if __name__ == "__main__":
    unittest.main()
