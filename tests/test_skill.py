"""The agent-skill package has the shape a marketplace upload expects, and the same lint
rules hold inside it as everywhere else."""

import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kit.lint import check_em_dashes, check_identity, check_unresolved, check_vocabulary  # noqa: E402
from kit.skill import SKILL_NAME, build_skill, check_package, frontmatter  # noqa: E402

OUT = ROOT / "dist" / "_test_skill"


class TestSkill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = build_skill(OUT)

    def test_builds_without_errors(self):
        self.assertEqual(self.result["errors"], [])

    def test_package_passes_its_own_check(self):
        self.assertEqual(check_package(self.result["zip"]), [])

    def test_frontmatter_names_the_folder(self):
        meta = frontmatter((self.result["dir"] / "SKILL.md").read_text())
        self.assertEqual(meta["name"], SKILL_NAME)
        self.assertIn("never writes the article", " ".join(meta["description"].split()))

    def test_zip_matches_folder(self):
        with zipfile.ZipFile(self.result["zip"]) as zf:
            in_zip = {n.split("/", 1)[1] for n in zf.namelist()}
        self.assertEqual(in_zip, set(self.result["files"]))

    def test_entry_points_exist(self):
        for rel in ("RUNBOOK.md", "INVOCATION.md", "LICENSE.md", "production/00-orchestrator.md",
                    "discovery/00-orchestrator.md", "remediation/00-remediation.md",
                    "tools/corpus_tools.py"):
            self.assertTrue((self.result["dir"] / rel).is_file(), rel)
        self.assertFalse(list(self.result["dir"].rglob(".lintmeta.json")))

    def test_package_names_no_file_it_does_not_ship(self):
        for path in self.result["dir"].rglob("*.md"):
            self.assertNotIn("COMMERCIAL-LICENSE.md", path.read_text(), str(path))

    def test_lint_rules_hold_in_the_package(self):
        files = [p for p in self.result["dir"].rglob("*") if p.is_file()]
        meta = self.result["lintmeta"]
        findings = (check_unresolved(files) + check_vocabulary(files)
                    + check_em_dashes(files, meta["em_dash_exempt_substrings"], meta["em_dash_exempt_block_headers"])
                    + [f for f in check_identity(files) if f.severity == "error"])
        self.assertEqual([str(f) for f in findings], [])


if __name__ == "__main__":
    unittest.main()
