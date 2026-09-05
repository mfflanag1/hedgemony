from copy import deepcopy
import json
from pathlib import Path
import tempfile
import unittest

from hedgemony_bench.hedgemony_bench import load_environment
from hedgemony_bench.heldout import (
    PRIVATE_KEY_FILENAME,
    PRIVATE_MANIFEST_FILENAME,
    audit_private_split,
    build_heldout_dataset,
    build_private_manifest,
    build_public_commitment,
    build_public_samples,
    derive_qualified_core_seeds,
    derive_seed,
    verify_private_manifest,
    verify_public_samples,
)


TEST_KEY = bytes(range(32))


class HeldoutSplitTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = build_private_manifest(TEST_KEY, core_count=3, campaign_count=3)
        cls.samples = build_public_samples()
        cls.commitment = build_public_commitment(
            cls.manifest, cls.samples, "2026-08-21"
        )

    def test_seed_derivation_is_deterministic_and_namespaced(self):
        self.assertEqual(
            derive_seed(TEST_KEY, "core-candidate", 1),
            derive_seed(TEST_KEY, "core-candidate", 1),
        )
        self.assertNotEqual(
            derive_seed(TEST_KEY, "core-candidate", 1),
            derive_seed(TEST_KEY, "campaign", 1),
        )
        self.assertNotEqual(
            derive_seed(TEST_KEY, "core-candidate", 1),
            derive_seed(TEST_KEY, "core-candidate", 2),
        )

    def test_qualified_selection_is_deterministic_and_records_candidate_index(self):
        selected = derive_qualified_core_seeds(TEST_KEY, 3)
        self.assertEqual(selected, derive_qualified_core_seeds(TEST_KEY, 3))
        self.assertEqual(
            [entry["candidate_index"] for entry in self.manifest["core"]],
            [candidate_index for candidate_index, _ in selected],
        )
        self.assertTrue(self.manifest["core_quality_receipt"]["all_cells_pass"])

    def test_private_manifest_and_public_samples_regenerate(self):
        verify_private_manifest(TEST_KEY, self.manifest, self.commitment)
        verify_public_samples(self.samples)
        report = audit_private_split(self.manifest)
        self.assertEqual(report["private_prompt_hashes"], 18)

    def test_tampering_and_wrong_key_fail_closed(self):
        tampered = deepcopy(self.manifest)
        tampered["core"][0]["seed"] += 1
        with self.assertRaises(AssertionError):
            verify_private_manifest(TEST_KEY, tampered)
        with self.assertRaises(AssertionError):
            verify_private_manifest(b"x" * 32, self.manifest)

    def test_public_commitment_does_not_disclose_key_or_seeds(self):
        public_text = json.dumps(self.commitment)
        self.assertNotIn(TEST_KEY.hex(), public_text)
        for suite in ("core", "campaign"):
            for entry in self.manifest[suite]:
                self.assertNotIn(str(entry["seed"]), public_text)

    def test_served_rows_do_not_disclose_private_seeds(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / PRIVATE_KEY_FILENAME).write_text(TEST_KEY.hex() + "\n")
            (root / PRIVATE_MANIFEST_FILENAME).write_text(json.dumps(self.manifest))
            dataset = build_heldout_dataset(root, "core")
            rendered = json.dumps(dataset.to_list())
            for entry in self.manifest["core"]:
                self.assertNotIn(str(entry["seed"]), rendered)
            self.assertEqual(len(dataset), 12)

    def test_loader_requires_external_private_material(self):
        with self.assertRaisesRegex(ValueError, "private_dir is required"):
            load_environment(suite="heldout_core")

    def test_loader_builds_both_private_suites(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / PRIVATE_KEY_FILENAME).write_text(TEST_KEY.hex() + "\n")
            (root / PRIVATE_MANIFEST_FILENAME).write_text(json.dumps(self.manifest))
            core = load_environment(
                suite="heldout_core", private_dir=str(root), max_examples=2
            )
            campaign = load_environment(
                suite="heldout_campaign", private_dir=str(root), max_examples=1
            )
            self.assertEqual(len(core.eval_dataset), 2)
            self.assertEqual(len(campaign.eval_dataset), 1)


if __name__ == "__main__":
    unittest.main()
