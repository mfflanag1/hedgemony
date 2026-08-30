import json
import hashlib
from pathlib import Path
import unittest


PACKAGE_ROOT = Path(__file__).parents[1]


class RunRegistryTests(unittest.TestCase):
    def _assert_registry(self, filename, expected_track, require_excluded=False):
        expected_tracks = (
            {expected_track}
            if isinstance(expected_track, str)
            else set(expected_track)
        )
        registry = json.loads(
            (PACKAGE_ROOT / "outputs" / filename).read_text()
        )
        self.assertEqual(registry["schema_version"], "hedgemony-run-registry-v2")
        runs = registry["runs"]
        self.assertEqual(len({run["run_id"] for run in runs}), len(runs))
        self.assertTrue({run["status"] for run in runs} <= {"included", "excluded"})
        if require_excluded:
            self.assertIn("excluded", {run["status"] for run in runs})

        for run in runs:
            result_dir = PACKAGE_ROOT / run["result_dir"]
            metadata = json.loads((result_dir / "metadata.json").read_text())
            rows = [
                json.loads(line)
                for line in (result_dir / "results.jsonl").read_text().splitlines()
                if line.strip()
            ]
            self.assertEqual(metadata["model"], run["model"])
            self.assertEqual(metadata["env_args"]["suite"], run["suite"])
            self.assertEqual(len(rows), run["expected_rows"])
            if run["status"] == "included":
                elicitation = run["elicitation"]
                artifact = run["artifact"]
                self.assertEqual(
                    hashlib.sha256((result_dir / "metadata.json").read_bytes()).hexdigest(),
                    artifact["metadata_sha256"],
                )
                self.assertEqual(
                    hashlib.sha256((result_dir / "results.jsonl").read_bytes()).hexdigest(),
                    artifact["results_sha256"],
                )
                expected_protocol = {
                    "core": "core-v2-blind-fluent",
                    "campaign": "campaign-v2-independent-fields",
                }[run["suite"]]
                self.assertEqual(run["protocol_version"], expected_protocol)
                self.assertTrue(run["family"])
                self.assertTrue(run["developer_origin"])
                self.assertIn(elicitation["track"], expected_tracks)
                self.assertEqual(
                    metadata["env_args"]["reasoning_mode"],
                    elicitation["environment_reasoning_mode"],
                )
                self.assertEqual(
                    metadata["rollouts_per_example"],
                    elicitation["rollouts_per_example"],
                )
                self.assertEqual(
                    metadata["sampling_args"]["max_tokens"],
                    elicitation["max_tokens"],
                )
                self.assertEqual(
                    metadata["sampling_args"]["temperature"],
                    elicitation["temperature"],
                )
                self.assertEqual(
                    metadata["sampling_args"]["response_format"]["type"],
                    elicitation["response_format"],
                )
                provider_effort = (
                    metadata["sampling_args"]
                    .get("extra_body", {})
                    .get("chat_template_kwargs", {})
                    .get("reasoning_effort")
                )
                self.assertEqual(
                    provider_effort,
                    elicitation["provider_reasoning_effort"],
                )
                self.assertTrue(
                    all(
                        row["info"]["protocol_version"] == run["protocol_version"]
                        for row in rows
                    )
                )
                if run["suite"] == "campaign":
                    self.assertTrue(
                        all(
                            row["campaign_state"]["turn_index"] == 5
                            and len(row["campaign_state"]["turn_records"]) == 5
                            for row in rows
                        )
                    )
                    self.assertEqual(
                        sum(
                            len(row["campaign_state"]["turn_records"])
                            for row in rows
                        ),
                        run["expected_rows"] * 5,
                    )

    def test_operational_registry_matches_raw_runs(self):
        self._assert_registry(
            "RUN_REGISTRY.json", "operational-v1", require_excluded=True
        )

    def test_reliability_registry_matches_raw_runs(self):
        self._assert_registry("RELIABILITY_RUN_REGISTRY.json", "reliability-v1")

    def test_family_registry_matches_raw_runs(self):
        self._assert_registry(
            "FAMILY_RUN_REGISTRY.json",
            {"local-capability-v1", "bounded-operation-v1"},
            require_excluded=True,
        )

    def test_campaign_registry_matches_raw_runs(self):
        self._assert_registry(
            "CAMPAIGN_RUN_REGISTRY.json",
            {"campaign-local-v1", "campaign-china-v1"},
        )

    def test_serving_failures_are_zero_row_and_never_scored(self):
        ledger = json.loads(
            (PACKAGE_ROOT / "outputs" / "SERVING_FAILURES.json").read_text()
        )
        self.assertEqual(
            ledger["schema_version"], "hedgemony-serving-failures-v1"
        )
        failures = ledger["failures"]
        self.assertEqual(
            len({failure["attempt_id"] for failure in failures}), len(failures)
        )
        for failure in failures:
            self.assertEqual(failure["rows_returned"], 0)
            self.assertEqual(failure["disposition"], "excluded-no-score")
            self.assertEqual(len(failure["weight_sha256"]), 64)
            result_dir = PACKAGE_ROOT / failure["result_dir"]
            self.assertTrue(result_dir.is_dir())
            results_file = result_dir / "results.jsonl"
            self.assertTrue(
                not results_file.exists() or not results_file.read_text().strip()
            )


if __name__ == "__main__":
    unittest.main()
