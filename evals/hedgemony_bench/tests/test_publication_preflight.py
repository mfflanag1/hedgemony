from pathlib import Path
import subprocess
import unittest

from hedgemony_bench.publication_preflight import build_publication_preflight


REPO_ROOT = Path(__file__).parents[3]


class PublicationPreflightTests(unittest.TestCase):
    def test_current_committed_delta_stays_inside_publication_scope(self):
        base = subprocess.run(
            ["git", "merge-base", "HEAD", "origin/main"],
            cwd=REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        report = build_publication_preflight(
            REPO_ROOT,
            base_ref=base,
            head_ref="HEAD",
            repository_url="https://github.com/mfflanag1/hedgemony",
            default_branch="main",
            visibility="PUBLIC",
            release_branch="codex/hedgemony-bench-winning-checkpoint",
            release_branch_remote_exists=False,
            observed_date="2026-08-23",
        )
        self.assertTrue(report["technical_preflight_passed"])
        self.assertEqual(report["release_delta"]["unexpected_paths"], [])
        self.assertEqual(report["release_delta"]["deleted_paths"], [])
        self.assertFalse(report["publication_gate_closed"])
        self.assertEqual(
            report["actions_performed"],
            {
                "branch_pushed": False,
                "pull_request_opened": False,
                "repository_published": False,
                "microsite_deployed": False,
            },
        )
