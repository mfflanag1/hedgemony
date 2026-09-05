import unittest

from hedgemony_bench.manifest import build_protocol_manifest, content_hash


class ManifestTests(unittest.TestCase):
    def test_manifest_is_deterministic_and_complete(self):
        first = build_protocol_manifest()
        second = build_protocol_manifest()
        self.assertEqual(first, second)
        self.assertEqual(first["counts"]["core_served_episodes"], 48)
        self.assertEqual(first["counts"]["campaign_served_rollouts"], 40)
        self.assertEqual(first["counts"]["unique_underlying_decisions"], 112)
        self.assertEqual(first["counts"]["served_decisions"], 248)
        self.assertEqual(first["core_protocol_version"], "core-v2-blind-fluent")
        self.assertEqual(
            first["campaign_protocol_version"], "campaign-v2-independent-fields"
        )
        body = {key: value for key, value in first.items() if key != "root_sha256"}
        self.assertEqual(first["root_sha256"], content_hash(body))
        self.assertEqual(len({item["prompt_sha256"] for item in first["core"]}), 48)


if __name__ == "__main__":
    unittest.main()
