"""The assistant edits; it never writes the article.

This is the rule the toolkit exists to enforce, and the one most likely to erode: the
generation-era phrasing reads naturally, so it creeps back a sentence at a time during any
rewrite. The lint is what stops that, and these tests are what stop the lint from being
quietly defanged.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kit.lint import (VOCABULARY_FILE, _vocabulary_rules, check_vocabulary,  # noqa: E402
                      dist_files, tracked_files)
from kit.render import DIST  # noqa: E402


class TestVocabularyInTrackedFiles(unittest.TestCase):
    def test_tracked_files_clean(self):
        findings = check_vocabulary(tracked_files())
        self.assertEqual([str(f) for f in findings], [])

    def test_rendered_output_clean(self):
        rendered = [f for d in sorted(DIST.glob("*/*")) if d.is_dir() for f in dist_files(d)]
        if not rendered:
            self.skipTest("no render on disk; run `python build.py build --all` first")
        findings = check_vocabulary(rendered)
        self.assertEqual([str(f) for f in findings], [])


class TestVocabularyRules(unittest.TestCase):
    """The rules themselves: broad enough to catch drift, narrow enough to stay believable."""

    def setUp(self):
        self.allow, self.ban = _vocabulary_rules()

    def test_rules_are_loaded(self):
        self.assertTrue(VOCABULARY_FILE.is_file())
        self.assertGreaterEqual(len(self.ban), 5, "too few rules to catch anything")

    def _flag(self, line):
        tmp = ROOT / "dist" / "_vocab_probe.md"
        tmp.parent.mkdir(parents=True, exist_ok=True)
        tmp.write_text(line + "\n")
        try:
            return bool(check_vocabulary([tmp]))
        finally:
            tmp.unlink()

    def test_catches_the_assistant_writing(self):
        for line in [
            "You write the article from the research notes.",
            "Write the finished essay to draft.md.",
            "The writer step weaves the cross-links into the body.",
            "Generate the prose for each section.",
            "Read and execute 02-write.md.",
        ]:
            with self.subTest(line=line):
                self.assertTrue(self._flag(line), f"not caught: {line}")

    def test_allows_the_author_writing_and_file_writes(self):
        for line in [
            "The author wrote draft.md, and you did not.",
            "Your turn. Write the article from the spine and save it in the run folder.",
            "You do not write the article, and you never draft a section.",
            "Write the file with your file write tool, then return a summary.",
            "The step writes titles.md into the run folder.",
            "A template may never ask the assistant to write prose.",
        ]:
            with self.subTest(line=line):
                self.assertFalse(self._flag(line), f"false positive: {line}")


if __name__ == "__main__":
    unittest.main()
