"""The identity leak scan, run as a test (ADR-023)."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kit.lint import (check_capability_fallbacks, check_em_dashes, check_identity,  # noqa: E402
                      check_platform_branching, identity_denylist, tracked_files)
from kit.config import load_yaml  # noqa: E402


class TestNoIdentityInTrackedFiles(unittest.TestCase):
    def test_tracked_files_clean(self):
        errors = [f for f in check_identity(tracked_files()) if f.severity == "error"]
        self.assertEqual([str(e) for e in errors], [])

    def test_local_identity_is_ignored_by_git(self):
        names = {p.name for p in tracked_files()}
        self.assertNotIn("identity.local.yaml", names)
        self.assertNotIn("denylist.local.txt", names)

    def test_source_is_not_tracked(self):
        self.assertFalse(any("source" in p.relative_to(ROOT).parts[:1] for p in tracked_files()))

    @unittest.skipUnless((ROOT / "identity.local.yaml").exists(), "no local identity on this machine")
    def test_example_identity_shares_no_value_with_local(self):
        example = (ROOT / "identity.example.yaml").read_text().lower()
        for value in identity_denylist():
            self.assertNotIn(value.lower(), example, "identity.example.yaml repeats a real value")


class TestTemplateRules(unittest.TestCase):
    def test_no_platform_branching(self):
        self.assertEqual([str(f) for f in check_platform_branching()], [])

    def test_every_capability_branch_has_a_fallback(self):
        self.assertEqual([str(f) for f in check_capability_fallbacks()], [])

    def test_no_em_dashes_in_tracked_files(self):
        example = load_yaml(ROOT / "identity.example.yaml")
        exempt = [s["title_prefix"].strip() for s in example.get("series", [])]
        self.assertEqual([str(f) for f in check_em_dashes(tracked_files(), exempt, ["## Related Reading"])], [])


if __name__ == "__main__":
    unittest.main()
