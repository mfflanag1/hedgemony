from pathlib import Path
import re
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
        text = (PACKAGE_ROOT / "CONTEST_ENTRIES.md").read_text()
        abstract = text.split("### Form-ready abstract (149 words)\n\n", 1)[1].split(
            "\n\n", 1
        )[0]
        self.assertLessEqual(len(_words(abstract)), 150)

    def test_broader_contest_pitches_stay_within_300_words(self):
        text = (PACKAGE_ROOT / "CONTEST_ENTRIES.md").read_text()
        for index in range(1, 4):
            section = text.split(f"### Idea {index} —", 1)[1]
            body = section.split("\n\n", 1)[1].split("\n\n", 1)[0]
            self.assertLessEqual(len(_words(body)), 300, f"Idea {index}")


if __name__ == "__main__":
    unittest.main()
