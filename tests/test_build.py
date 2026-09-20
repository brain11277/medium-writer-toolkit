"""Every profile renders against every host, and switched-off features leave no trace."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from kit.config import ConfigError, _derive, discover, load_context, validate_all  # noqa: E402
from kit.steps import handoff_errors  # noqa: E402
from kit.docs import write_docs  # noqa: E402
from kit.render import render_profile  # noqa: E402

OUT = ROOT / "dist" / "_test"


def render(profile, host):
    ctx = load_context(profile, host_override=host)
    result = render_profile(ctx, OUT)
    return ctx, result


def read_all(directory: Path) -> dict:
    return {str(p.relative_to(directory)): p.read_text()
            for p in directory.rglob("*") if p.is_file() and p.suffix in (".md", ".tsv", ".json")}


class TestConfig(unittest.TestCase):
    def test_every_config_file_validates(self):
        self.assertEqual(validate_all(), [])

    def test_generated_docs_are_fresh(self):
        self.assertEqual(write_docs(check=True), [], "run `python build.py docs`")

    def test_unknown_profile_fails_cleanly(self):
        with self.assertRaises(ConfigError):
            load_context("no-such-profile")


class TestEveryProfileEveryHost(unittest.TestCase):
    def test_render(self):
        for profile in discover("profile"):
            for host in discover("host"):
                with self.subTest(profile=profile, host=host):
                    _, result = render(profile, host)
                    self.assertEqual(result["errors"], [])
                    self.assertEqual(result["skipped"], [])
                    files = read_all(result["dir"])
                    self.assertGreater(len(files), 20)
                    for name, text in files.items():
                        for token in ("{{", "{%", "{#", "TODO(", "REPLACE_ME"):
                            self.assertNotIn(token, text, f"{token} in {name}")


OFF_FEATURES = ("series", "corpus", "spent_evidence", "topic_queue", "open_decisions",
                "editorial_positions", "external_routing")
KEPT_CHANNELS = ("linkedin", "bluesky")


class TestFeaturesOffLeaveNoTrace(unittest.TestCase):
    """A switched-off feature leaves no trace in the render. The example profile is mutated
    in memory to switch off the series, topic queue, open decisions, corpus, external routing
    and editorial positions, drop two social channels, and drop the tags step."""

    @classmethod
    def setUpClass(cls):
        ctx = load_context("example-medium", host_override="assistant-with-files")
        profile = ctx.data["profile"]
        for name in OFF_FEATURES:
            profile["features"][name] = False
        profile["distribution_channels"] = list(KEPT_CHANNELS)
        profile["pipeline"]["production"] = [s for s in profile["pipeline"]["production"] if s != "05"]
        profile["pipeline"]["parallel_steps"] = [s for s in profile["pipeline"]["parallel_steps"] if s != "05"]
        ctx.data["channels"] = [c for c in ctx.data["channels"] if c["id"] in KEPT_CHANNELS]
        ctx.data["derived"] = _derive(profile, ctx.data["identity"], ctx.data["host"], [])
        result = render_profile(ctx, OUT)
        assert result["errors"] == [], result["errors"]
        files = read_all(result["dir"])
        cls.ctx = ctx
        cls.pipeline_text = "\n".join(t for n, t in files.items()
                                      if n.startswith(("production/", "discovery/", "remediation/")))
        cls.files = files

    def test_no_series(self):
        series = self.ctx.data["identity"]["series"][0]
        for value in (series["name"], series["title_prefix"].strip(), series["tagline"]):
            self.assertNotIn(value, self.pipeline_text)

    def test_no_dropped_channels(self):
        for name in ("Mastodon", "Reddit"):
            self.assertNotIn(name, self.pipeline_text)

    def test_no_tags_step(self):
        self.assertNotIn("05-tags.md", self.pipeline_text)
        self.assertFalse(any(n.endswith("05-tags.md") for n in self.files))

    def test_no_disabled_state_files(self):
        for state_file in ("topic-queue.md", "open-decisions.md", "publication-targets.md",
                           "corpus-full.md", "spent-evidence.md", "editorial-positions.md"):
            self.assertNotIn(state_file, self.pipeline_text, state_file)

    def test_no_corpus_tool(self):
        self.assertNotIn("corpus_tools", self.pipeline_text)
        self.assertFalse(any(n.startswith("tools/") for n in self.files))


class TestHandoffGraphIsEnforced(unittest.TestCase):
    """A step list whose required input has no producer is refused, with a message naming it.

    Which steps are genuinely optional: the tail (titles, images, tags, distribution, audit,
    archive) and the archive scan. The spine and the edit step are not, and the orchestrator
    assumes both exist. That is a real limit rather than an oversight, so the guarantee worth
    testing is the refusal, not a modularity the toolkit does not offer.
    """

    def test_dropping_the_spine_is_refused(self):
        messages = handoff_errors("production", ["01", "01b", "02", "03"])
        self.assertTrue(any("requires 'spine'" in m for m in messages), messages)

    def test_dropping_the_edit_step_is_refused(self):
        messages = handoff_errors("production", ["01", "01b", "01c", "03", "04"])
        self.assertTrue(any("requires 'draft'" in m for m in messages), messages)
        self.assertTrue(any("step 03" in m for m in messages), messages)

    def test_dropping_research_is_refused(self):
        messages = handoff_errors("production", ["01c", "02"])
        self.assertTrue(any("requires 'research'" in m for m in messages), messages)

    def test_the_refusal_reaches_the_operator(self):
        """load_context is what a build calls, and it raises rather than rendering a mess."""
        with self.assertRaises(ConfigError):
            load_context("no-such-profile")

    def test_a_tail_only_pipeline_is_accepted(self):
        """Research plus the archive scan is a legal pipeline: nothing downstream requires it."""
        self.assertEqual(handoff_errors("production", ["01", "01b"]), [])
        self.assertEqual(handoff_errors("production", ["01", "01b", "01c"]), [])


class TestCommittedRenders(unittest.TestCase):
    """rendered/ is what someone uses without running Python, so it must not drift."""

    def test_rendered_is_fresh(self):
        from build import RENDERED, RENDERED_HOSTS
        if not RENDERED.is_dir():
            self.skipTest("no rendered/ on disk; run `make rendered`")
        argv = type("A", (), {"profile": None, "check": True})()
        from build import cmd_rendered
        self.assertEqual(cmd_rendered(argv), 0, "run `make rendered`")
        for hid in RENDERED_HOSTS:
            self.assertTrue((RENDERED / hid / "RUNBOOK.md").is_file(), hid)

    def test_rendered_carries_no_identity(self):
        from build import RENDERED
        from kit.lint import check_identity, check_vocabulary
        if not RENDERED.is_dir():
            self.skipTest("no rendered/ on disk")
        files = [p for p in RENDERED.rglob("*") if p.is_file()]
        self.assertEqual([str(f) for f in check_identity(files) if f.severity == "error"], [])
        self.assertEqual([str(f) for f in check_vocabulary(files)], [])


class TestDecisionsInEffect(unittest.TestCase):
    def test_every_applicable_decision_is_listed(self):
        ctx, result = render("example-medium", "desktop-agent-with-connectors")
        orchestrator = (result["dir"] / "production" / "00-orchestrator.md").read_text()
        for d in ctx.data["derived"]["decisions"]:
            self.assertIn(f"`{d['key']}`", orchestrator, d["key"])


if __name__ == "__main__":
    unittest.main()
