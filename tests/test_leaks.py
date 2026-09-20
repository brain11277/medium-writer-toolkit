"""The identity and lineage leak scans, run as tests (ADR-019).

The lint runs these too. They are tests as well because `make test` is what runs before a
push, and a leak is the one defect that cannot be fixed after the fact.
"""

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

    @unittest.skipUnless((ROOT / "identity.local.yaml").exists(), "no local identity on this machine")
    def test_example_identity_shares_no_value_with_local(self):
        example = (ROOT / "identity.example.yaml").read_text().lower()
        for value in identity_denylist():
            self.assertNotIn(value.lower(), example, "identity.example.yaml repeats a real value")


class TestLineageDenylistIsGeneric(unittest.TestCase):
    """The tracked denylist must not itself say what was scrubbed (ADR-019).

    A denylist is read by anyone who clones the repo. Listing a private repo's name or a
    real person's counts there would publish the thing the scan exists to keep out.
    """

    def setUp(self):
        path = ROOT / "lineage-denylist.txt"
        self.terms = [ln.strip() for ln in path.read_text().splitlines()
                      if ln.strip() and not ln.startswith("#")]

    def test_has_terms(self):
        self.assertGreaterEqual(len(self.terms), 5)

    def test_terms_carry_no_private_values(self):
        """No lineage term may repeat a value from the gitignored identity denylist."""
        private = [v.lower() for v in identity_denylist()
                   if v.lower() not in {t.lower() for t in self.terms}]
        for term in self.terms:
            for value in private:
                self.assertNotIn(value, term.lower(),
                                 f"lineage term {term!r} repeats a private value")

    def test_terms_are_long_enough_to_mean_something(self):
        """A term shorter than the scan's minimum is never applied, so it is a false comfort."""
        from kit.lint import MIN_TOKEN
        short = [t for t in self.terms if len(t) < MIN_TOKEN]
        self.assertEqual(short, [])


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
