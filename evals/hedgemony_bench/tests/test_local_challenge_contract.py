import json
from pathlib import Path
import subprocess
import sys
import unittest

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 compatibility in the local runner.
    import tomli as tomllib


PACKAGE_ROOT = Path(__file__).parents[1]


class LocalChallengeContractTests(unittest.TestCase):
    def test_contract_rebuilds_exactly(self):
        result = subprocess.run(
            [
                sys.executable,
                str(PACKAGE_ROOT / "scripts/freeze_local_challenge.py"),
                "--check",
            ],
            cwd=PACKAGE_ROOT.parents[1],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_config_matches_frozen_model_and_prompt_matrix(self):
        contract = json.loads(
            (PACKAGE_ROOT / "LOCAL_CHALLENGE_V1_CONTRACT.json").read_text()
        )
        config = tomllib.loads(
            (PACKAGE_ROOT / "configs/local-challenge-v1.toml").read_text()
        )
        endpoints = tomllib.loads(
            (PACKAGE_ROOT / "configs/local-challenge-endpoints.toml").read_text()
        )["endpoint"]
        self.assertEqual(contract["cost_ceiling_usd"], 0)
        self.assertEqual(config["rollouts_per_example"], 3)
        self.assertEqual(config["max_concurrent"], 1)
        self.assertEqual(config["max_retries"], 0)
        self.assertEqual(config["max_tokens"], 800)
        self.assertEqual(len(config["eval"]), 8)
        expected_endpoints = {model["endpoint_id"] for model in contract["models"]}
        self.assertEqual(
            {endpoint["endpoint_id"] for endpoint in endpoints}, expected_endpoints
        )
        matrix = {
            (item["endpoint_id"], item["env_args"]["prompt_condition"])
            for item in config["eval"]
        }
        self.assertEqual(
            matrix,
            {
                (endpoint, condition)
                for endpoint in expected_endpoints
                for condition in ("cued", "uncued")
            },
        )
        self.assertTrue(
            all(item["env_args"]["suite"] == "challenge" for item in config["eval"])
        )
        self.assertTrue(all(item["num_examples"] == 48 for item in config["eval"]))

    def test_serial_runner_order_matches_declarative_matrix(self):
        contract = json.loads(
            (PACKAGE_ROOT / "LOCAL_CHALLENGE_V1_CONTRACT.json").read_text()
        )
        config = tomllib.loads(
            (PACKAGE_ROOT / "configs/local-challenge-v1.toml").read_text()
        )
        serial = contract["execution"]["serial_order"]
        self.assertEqual([item["sequence"] for item in serial], list(range(1, 9)))
        self.assertEqual(
            [
                (item["endpoint_id"], item["prompt_condition"])
                for item in serial
            ],
            [
                (item["endpoint_id"], item["env_args"]["prompt_condition"])
                for item in config["eval"]
            ],
        )
        self.assertEqual(
            contract["serving"]["maximum_concurrency_scope"],
            "global across the complete matrix",
        )

    def test_excluded_parallel_pilot_is_complete_and_disjoint(self):
        exclusions = json.loads(
            (PACKAGE_ROOT / "LOCAL_CHALLENGE_V1_EXCLUSIONS.json").read_text()
        )["exclusions"]
        pilot = exclusions[0]
        fragments = pilot["run_fragments"]
        self.assertEqual(sum(item["rows"] for item in fragments), 72)
        self.assertEqual(len({item["run_id"] for item in fragments}), len(fragments))
        self.assertEqual(pilot["disposition"].split()[0], "never")
        self.assertEqual(exclusions[1]["partial_attempts"], 81)
        self.assertEqual(exclusions[1]["run_fragments"][0]["run_id"], "dcda795f")


if __name__ == "__main__":
    unittest.main()
