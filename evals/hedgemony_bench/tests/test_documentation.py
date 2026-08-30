from pathlib import Path
import re
import subprocess
import sys
import unittest


PACKAGE_ROOT = Path(__file__).parents[1]
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def _words(text: str) -> list[str]:
    return re.findall(r"\b[\w’'-]+\b", text)


class DocumentationTests(unittest.TestCase):
    def test_relative_markdown_links_resolve(self):
        broken = []
        for document in PACKAGE_ROOT.rglob("*.md"):
            for target in MARKDOWN_LINK.findall(document.read_text()):
                if target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                path_part = target.split("#", 1)[0]
                if not path_part:
                    continue
                resolved = (document.parent / path_part).resolve()
                if not resolved.exists():
                    broken.append(f"{document.relative_to(PACKAGE_ROOT)} -> {target}")
        self.assertEqual(broken, [])

    def test_contest_form_abstract_stays_within_150_words(self):
        text = (PACKAGE_ROOT / "FINAL_SUBMISSION.md").read_text()
        abstract = text.split("**Abstract (150 words):**\n\n", 1)[1].split(
            "\n\n**Microsite", 1
        )[0]
        self.assertEqual(len(_words(abstract)), 150)

    def test_final_packet_covers_every_required_evaluation_form_field(self):
        text = (PACKAGE_ROOT / "FINAL_SUBMISSION.md").read_text()
        for field in (
            "**Name:**",
            "**Email:**",
            "**LinkedIn URL (optional):**",
            "**Two-sentence publication bio:**",
            "**Evaluation title:**",
            "**Abstract (150 words):**",
            "**Microsite:**",
            "**GitHub repository:**",
            "**Work interest:**",
        ):
            self.assertIn(field, text)

    def test_recommended_broader_contest_pitch_stays_within_300_words(self):
        text = (PACKAGE_ROOT / "FINAL_SUBMISSION.md").read_text()
        pitch = text.split("**Pitch (under 300 words):**\n\n", 1)[1].split(
            "\n\n**Work interest:**", 1
        )[0]
        self.assertLessEqual(len(_words(pitch)), 300)

    def test_live_form_audit_and_canonical_copy_do_not_drift(self):
        final = (PACKAGE_ROOT / "FINAL_SUBMISSION.md").read_text()
        entries = (PACKAGE_ROOT / "CONTEST_ENTRIES.md").read_text()
        title = re.search(r"\*\*Evaluation title:\*\* \*\*(.+?)\*\*", final)
        self.assertIsNotNone(title)
        self.assertIn(f"**{title.group(1)}**", entries)

        final_abstract = final.split("**Abstract (150 words):**\n\n", 1)[1].split(
            "\n\n**Microsite", 1
        )[0]
        entries_abstract = entries.split("### Form-ready abstract (150 words)\n\n", 1)[
            1
        ].split("\n\nThe evaluation form additionally", 1)[0]
        self.assertEqual(entries_abstract, final_abstract)

        final_pitch = final.split("**Pitch (under 300 words):**\n\n", 1)[1].split(
            "\n\n**Work interest:**", 1
        )[0]
        entries_pitch = entries.split(
            "### Idea 1 — The AI That Knew the Odds and Still Made the Wrong Move\n\n",
            1,
        )[1].split("\n\n### Idea 2", 1)[0]
        self.assertEqual(entries_pitch, final_pitch)
        self.assertIn("Both live forms were rechecked read-only on August 24, 2026", entries)
        self.assertIn("published August 23 deadline has passed", entries)

    def test_final_packet_covers_required_broader_form_fields(self):
        text = (PACKAGE_ROOT / "FINAL_SUBMISSION.md").read_text()
        for field in (
            "**Name:** `[CONTRIBUTOR NAME]`",
            "**Email (optional):**",
            "**LinkedIn/personal site/prior work:**",
            "**Title:** **The AI That Knew the Odds and Still Made the Wrong Move**",
            "**Pitch (under 300 words):**",
            "**Work interest:** `[FULL TIME / PART TIME / NO, JUST WANNA SUBMIT FOR THIS CONTEST]`",
        ):
            self.assertIn(field, text)

    def test_broader_contest_pitches_stay_within_300_words(self):
        text = (PACKAGE_ROOT / "CONTEST_ENTRIES.md").read_text()
        for index in range(1, 4):
            section = text.split(f"### Idea {index} —", 1)[1]
            body = section.split("\n", 1)[1]
            body = re.split(r"\n### |\n## ", body, maxsplit=1)[0]
            self.assertLessEqual(len(_words(body)), 300, f"Idea {index}")

    def test_submission_bundle_contains_every_named_deliverable(self):
        submission = PACKAGE_ROOT / "submission"
        for relative in (
            "README.md",
            "ESSAY.md",
            "METHODOLOGY_APPENDIX.md",
            "figures/README.md",
            "figures/01-reasoning-budget-fork.svg",
            "figures/02-belief-execution-gap.svg",
            "figures/03-intent-execution-gap.svg",
            "figures/04-weight-sensitivity.svg",
            "figures/05-construct-challenge.svg",
            "figures/06-prompt-ablation.svg",
            "figures/07-shortcut-audit.svg",
            "figures/08-reasoning-mechanism.svg",
        ):
            self.assertTrue((submission / relative).is_file(), relative)

        essay = (submission / "ESSAY.md").read_text()
        appendix = (submission / "METHODOLOGY_APPENDIX.md").read_text()
        self.assertGreaterEqual(len(_words(essay)), 1500)
        self.assertIn("## 12. Remaining weaknesses and closure tests", appendix)
        self.assertIn("../REPRODUCIBILITY.md", (submission / "README.md").read_text())

    def test_essay_claim_ids_resolve_to_the_claims_ledger(self):
        essay = (PACKAGE_ROOT / "submission" / "ESSAY.md").read_text()
        ledger = (PACKAGE_ROOT / "CLAIMS_TO_EVIDENCE.md").read_text()
        expected = {f"C{index}" for index in range(1, 18)}
        essay_ids = set(re.findall(r"\[C(\d+)\]", essay))
        essay_ids = {f"C{value}" for value in essay_ids}
        ledger_ids = set(re.findall(r"\| (C\d+) \|", ledger))
        self.assertEqual(essay_ids, expected)
        self.assertTrue(expected.issubset(ledger_ids))

    def test_submission_svgs_have_accessible_metadata(self):
        figures = PACKAGE_ROOT / "submission" / "figures"
        for figure in sorted(figures.glob("*.svg")):
            text = figure.read_text()
            self.assertIn('role="img"', text, figure.name)
            self.assertIn("<title", text, figure.name)
            self.assertIn("<desc", text, figure.name)

    def test_submission_figures_rebuild_exactly(self):
        result = subprocess.run(
            [
                sys.executable,
                str(PACKAGE_ROOT / "scripts" / "submission_figures.py"),
                "--check",
            ],
            cwd=PACKAGE_ROOT.parents[1],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
