"""Golden files: a fresh render must match tests/golden/ exactly, so any template or config
change shows up as a reviewable diff. Regenerate with:

    python build.py build --all --update-golden
"""

import difflib
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from build import GOLDEN, GOLDEN_HOSTS  # noqa: E402
from kit.config import discover, load_context  # noqa: E402
from kit.render import render_profile  # noqa: E402

OUT = ROOT / "dist" / "_golden_check"


def files(directory: Path) -> dict:
    return {str(p.relative_to(directory)): p.read_bytes() for p in directory.rglob("*") if p.is_file()}


class TestGolden(unittest.TestCase):
    def test_renders_match_golden(self):
        for profile in discover("profile"):
            for host in GOLDEN_HOSTS:
                golden = GOLDEN / profile / host
                with self.subTest(profile=profile, host=host):
                    self.assertTrue(golden.is_dir(), f"missing {golden}; run build --all --update-golden")
                    result = render_profile(load_context(profile, host_override=host), OUT)
                    want, got = files(golden), files(result["dir"])
                    self.assertEqual(sorted(want), sorted(got), "file set differs from golden")
                    for name in want:
                        if want[name] != got[name]:
                            diff = "".join(difflib.unified_diff(
                                want[name].decode().splitlines(True), got[name].decode().splitlines(True),
                                f"golden/{name}", f"render/{name}", n=1))
                            self.fail(f"{profile}/{host}/{name} differs from golden:\n{diff[:3000]}")


if __name__ == "__main__":
    unittest.main()
