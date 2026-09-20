"""Behaviour suite: the rendered pipelines say what they are supposed to say.

Three parts:

1. TestChecklistRendered: every checklist entry's expect items appear in the example
   profile's render (example-medium, desktop-agent-with-connectors host, example
   identity). Entries marked known_gap run as expected failures.
2. TestConfigIsWired: mutation tests. Each changes one config value before rendering and
   asserts the text follows the change, so values come from config, not from templates.
3. TestNoToolOnlyPath: on a host without code execution, every line that mentions
   corpus_tools.py carries a manual fallback.

Run from the repo root: .venv/bin/python -m unittest tests.test_parity -v
"""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from kit.config import _derive, load_context  # noqa: E402
from kit.lint import check_em_dashes, check_identity  # noqa: E402
from kit.render import make_env  # noqa: E402
from kit.steps import PIPELINES  # noqa: E402

from parity_checklist import CHECKLIST  # noqa: E402

PROFILE = "example-medium"
HOST = "desktop-agent-with-connectors"
CHECKLIST_FILE = Path(__file__).resolve().parent / "parity_checklist.py"


def _found(item, text):
    return bool(item.search(text)) if hasattr(item, "search") else item in text


def _show(item):
    return "re:" + item.pattern if hasattr(item, "search") else item


def _render(template, mutate=None, host=HOST):
    """Render one template for the example profile after an optional config mutation."""
    ctx = load_context(PROFILE, host_override=host)
    if mutate:
        mutate(ctx)
    return make_env().get_template(template).render(**ctx.tracked())


# ---------------------------------------------------------------------------
# 1. Checklist against the render.

class TestChecklistRendered(unittest.TestCase):
    """One test per checklist entry; every template is rendered once for the class."""

    @classmethod
    def setUpClass(cls):
        ctx = load_context(PROFILE, host_override=HOST)
        env = make_env()
        variables = ctx.tracked()
        cls.rendered = {t: env.get_template(t).render(**variables)
                        for t in sorted({e["template"] for e in CHECKLIST})}


def _expect_test(entry):
    def test(self):
        text = self.rendered[entry["template"]]
        missing = [_show(x) for x in entry["expect"] if not _found(x, text)]
        self.assertEqual(missing, [], f"{entry['id']} ({entry['description']}) not rendered by templates/{entry['template']}")

    doc = f"{entry['id']}: {entry['description']}"
    if entry.get("known_gap"):
        test.__doc__ = f"{doc} [KNOWN GAP: {entry['known_gap']}]"
        return unittest.expectedFailure(test)
    test.__doc__ = doc
    return test


for _entry in CHECKLIST:
    setattr(TestChecklistRendered, "test_" + _entry["id"].replace("-", "_"), _expect_test(_entry))


class TestChecklistShape(unittest.TestCase):
    """The checklist itself: well formed, broad, and free of identity values and em dashes."""

    def test_entries_are_well_formed(self):
        ids = [e["id"] for e in CHECKLIST]
        self.assertEqual(len(ids), len(set(ids)), "duplicate checklist ids")
        allowed = {"id", "description", "template", "expect", "source", "known_gap"}
        for e in CHECKLIST:
            self.assertLessEqual(set(e), allowed, e["id"])
            self.assertTrue((ROOT / "templates" / e["template"]).is_file(), f"{e['id']}: no templates/{e['template']}")
            self.assertTrue(e["expect"], f"{e['id']}: empty expect")

    def test_every_step_and_both_orchestrators_are_covered(self):
        covered = {e["template"] for e in CHECKLIST}
        for name in ("production", "discovery"):
            for step in PIPELINES[name].values():
                self.assertIn(step.template, covered, f"no checklist entry for {step.template}")

    def test_checklist_is_broad(self):
        self.assertGreaterEqual(len(CHECKLIST), 120)

    def test_no_identity_values_or_em_dashes(self):
        files = [CHECKLIST_FILE, Path(__file__).resolve()]
        self.assertEqual([str(f) for f in check_identity(files) if f.severity == "error"], [])
        self.assertEqual([str(f) for f in check_em_dashes(files, [], [])], [])


# ---------------------------------------------------------------------------
# 3. Mutation tests: a changed config value changes the render.

class TestConfigIsWired(unittest.TestCase):

    def assertFollows(self, template, mutate, present, absent=()):
        text = _render(template, mutate)
        for s in present:
            self.assertIn(s, text, f"templates/{template} did not render the changed value")
        for s in absent:
            self.assertNotIn(s, text, f"templates/{template} still renders the old value")

    def test_profile_source_is_the_data_dict(self):
        # The mutation tests edit ctx.data["profile"]; tracked() wraps ctx.sources["profile"].
        ctx = load_context(PROFILE, host_override=HOST)
        self.assertIs(ctx.sources["profile"], ctx.data["profile"])
        self.assertIs(ctx.data["platforms_by_id"]["medium"], ctx.data["platform"])

    def test_archive_gate_override_phrase(self):
        def m(ctx):
            ctx.data["profile"]["gates"]["archive_scan"]["override_phrases"] = ["zebra phrase"]
        for t in ("production/01b-archive-scan.md.j2", "production/00-orchestrator.md.j2"):
            self.assertFollows(t, m, ["zebra phrase"], ["proceed past archive gate", "override archive gate"])

    def test_topic_concreteness_override_phrase(self):
        def m(ctx):
            ctx.data["profile"]["gates"]["topic_concreteness"]["override_phrase"] = "zebra concreteness phrase"
        self.assertFollows("production/00-orchestrator.md.j2", m,
                           ["`zebra concreteness phrase` is still accepted"], ["override topic concreteness gate"])

    def test_standard_word_range(self):
        def m(ctx):
            ctx.data["profile"]["modes"]["STANDARD"]["words"] = [1234, 1567]
        self.assertFollows("production/00-orchestrator.md.j2", m,
                           ["~7 min read, 1,234 to 1,567 words", "STANDARD mode: Confirm 1,234 to 1,567 words."], ["1,600 to 1,900"])
        self.assertFollows("production/01c-spine.md.j2", m, ["| STANDARD | 1,234 to 1,567 words |"], ["1,600 to 1,900"])
        self.assertFollows("production/07-audit.md.j2", m, ["STANDARD: 1,234 to 1,567 words"], ["1,600 to 1,900"])

    def test_tag_count(self):
        def m(ctx):
            ctx.data["platforms_by_id"]["medium"]["tags"]["count"] = 7
        self.assertFollows("production/05-tags.md.j2", m,
                           ["select the **7 most effective Medium tags**", "### A. Final Tag Table (7 tags)"],
                           ["**5 most effective", "Final Tag Table (5 tags)"])
        self.assertFollows("production/00-orchestrator.md.j2", m, ["Final 7 tags in priority order"], ["Final 5 tags"])

    def test_archive_scan_budget(self):
        def m(ctx):
            ctx.data["profile"]["budgets"]["archive_scan"]["reads"] = 17
        self.assertFollows("production/01b-archive-scan.md.j2", m,
                           ["and reads at 17.", "Reads used: [N of 17, across all surfaces]"], ["reads at 10", "[N of 10"])

    def test_discovery_budget_substep(self):
        def m(ctx):
            ctx.data["profile"]["budgets"]["discovery"]["archive_gap"]["reads"]["full_reads"] = [6, 14]
            # The step cap is derived from the sub-steps (B34); recompute it as the build does.
            ctx.data["derived"] = _derive(ctx.data["profile"], ctx.data["identity"], ctx.data["host"], [])
        self.assertFollows("discovery/2-archive-gap.md.j2", m,
                           ["full reads at 14 (full-read pass, Step 2.2: 6 to 14)", "select 6 to 14 articles for full reading"],
                           ["full reads at 12", "select 6 to 12 articles"])

    def test_rotation_read_window(self):
        def m(ctx):
            ctx.data["profile"]["rotation"]["read_window_rows"] = 20
        self.assertFollows("production/04-images.md.j2", m, ["Read the `## Log` table's most recent 20 rows"], ["most recent 12 rows"])
        self.assertFollows("production/06-distribution.md.j2", m, ["the `## Log` table's most recent 20 rows"], ["most recent 12 rows"])

    def test_pivot_crosslink_min(self):
        def m(ctx):
            ctx.data["profile"]["discovery"]["verdict"]["pivot_crosslink_min"] = 5
        self.assertFollows("discovery/5-verdict.md.j2", m, ["cross-link candidate set has 5+ anchor articles"], ["has 3+ anchor articles"])

    def test_banned_formula(self):
        def m(ctx):
            ctx.data["profile"]["voice"]["banned_formulas"].append("the zebra crossing")
        self.assertFollows("production/02-edit.md.j2", m, ["\"the zebra crossing\""], [])
        self.assertFollows("production/01c-spine.md.j2", m,
                           ["\"the zebra crossing\""], [])
        self.assertFollows("production/00-orchestrator.md.j2", m, ["N of 13 present"], ["N of 12 present"])

    def test_paragraph_mode_cap(self):
        def m(ctx):
            ctx.data["profile"]["voice"]["paragraphs"]["mode"] = "cap"
        self.assertFollows("production/02-edit.md.j2", m,
                           ["No paragraph runs longer than 3 sentences."], ["there is **no maximum**"])
        self.assertFollows("production/00-orchestrator.md.j2", m,
                           ["N over 3 sentences [must be 0]"], ["[defect above 80%]"])

    def test_disclosure_fixed_line(self):
        def m(ctx):
            ctx.data["profile"]["disclosure"]["mode"] = "fixed_line"
        self.assertFollows("production/02-edit.md.j2", m,
                           ["This profile carries a fixed disclosure line", "`Disclosure: <your exact wording>.`"],
                           ["This profile carries no standing disclosure line"])
        self.assertFollows("production/00-orchestrator.md.j2", m,
                           ["Disclosure line          [PRESENT | INSERTED]"], ["**No fixed disclosure line.**"])

    def test_archive_replace_predecessor(self):
        def never(ctx):
            ctx.data["profile"]["archive"]["replace_predecessor"] = "never"

        def auto(ctx):
            ctx.data["profile"]["archive"]["replace_predecessor"] = "auto_after_verify"
        ask = "`Trash <title> (<id>)? Reply yes or no.`"
        self.assertFollows("production/08-archive.md.j2", never, ["**Never trash.**", "RETAINED <id>, remove manually"], [ask])
        self.assertFollows("production/08-archive.md.j2", auto,
                           ["**Trash automatically only on a slug or ID match.**"], [ask, "**Never trash.**"])

    def test_distribution_channel_removed(self):
        def m(ctx):
            ctx.data["profile"]["distribution_channels"] = ["linkedin", "bluesky", "mastodon"]
            ctx.data["channels"] = [c for c in ctx.data["channels"] if c["id"] != "reddit"]
        self.assertFollows("production/06-distribution.md.j2", m,
                           ["**LinkedIn, Bluesky, and Mastodon**"], ["Reddit", "r/agile"])
        self.assertFollows("production/00-orchestrator.md.j2", m,
                           ["3 winner posts (LinkedIn, Bluesky, Mastodon)"], ["PLATFORM: Reddit", "not on Reddit"])

    def test_distribution_channel_removed_from_checklist_sequence(self):
        """A channel dropped from distribution_channels loses its line in the orchestrator's
        PUBLISHING SEQUENCE, exactly as step 06 drops it."""
        def m(ctx):
            ctx.data["profile"]["distribution_channels"] = ["linkedin", "bluesky", "mastodon"]
            ctx.data["channels"] = [c for c in ctx.data["channels"] if c["id"] != "reddit"]
        self.assertFollows("production/00-orchestrator.md.j2", m, [], ["Day 2 to 3: Reddit"])

    def test_series_feature_off(self):
        def m(ctx):
            ctx.data["profile"]["features"]["series"] = False
        self.assertFollows("production/00-orchestrator.md.j2", m, ["## STEP 1: RESEARCH"],
                           ["Your Weekly Series", "TOPIC CONCRETENESS CHECK", "Final Thoughts"])
        self.assertFollows("production/01c-spine.md.j2", m, ["## 3. What the outline has to satisfy"],
                           ["Your Weekly Series", "Final Thoughts", "series tagline"])

    def test_mode_label(self):
        def m(ctx):
            ctx.data["profile"]["modes"]["DEEP_DIVE"]["label"] = "LONG READ"
        self.assertFollows("production/00-orchestrator.md.j2", m,
                           ["LONG READ (~10 to 13 min read, 2,400 to 3,200 words)"], ["DEEP DIVE (~10 to 13 min read"])
        self.assertFollows("production/01-research.md.j2", m,
                           ["| LONG READ mode: | Double all minimums above |"], ["| DEEP DIVE mode: |"])
        self.assertFollows("production/01c-spine.md.j2", m,
                           ["| LONG READ | 2,400 to 3,200 words |"], ["| DEEP DIVE | 2,400"])

    def test_platform_headline_limit(self):
        def m(ctx):
            ctx.data["platforms_by_id"]["medium"]["fields"]["headline"]["hard_cap_chars"] = 88
        self.assertFollows("production/03-titles-seo.md.j2", m,
                           ["**Hard cap: 88 characters.**", "(target 55 to 70, hard cap 88)"], ["**Hard cap: 80 characters.**"])

    def test_open_decisions_threshold(self):
        def m(ctx):
            ctx.data["profile"]["empirical"]["open_decisions_threshold"]["value"] = 5
        self.assertFollows("production/00-orchestrator.md.j2", m,
                           ["OPEN DECISION AT 5+ FLAGS", "`Flags` count of 5 or more"], ["AT 3+ FLAGS", "count of 3 or more"])
        self.assertFollows("discovery/00-orchestrator.md.j2", m, ["at 5 or more flags"], ["at 3 or more flags"])

    def test_fix_list_max(self):
        def m(ctx):
            ctx.data["profile"]["audit"]["fix_list_max"] = 4
        self.assertFollows("production/07-audit.md.j2", m, ["**Soft cap of 4 issues.**"], ["Soft cap of 5 issues"])

    def test_edit_apply_mode_sheet_only(self):
        """sheet_only must leave the author's file alone, everywhere that decision shows."""
        def m(ctx):
            ctx.data["profile"]["edit"]["apply_mode"] = "sheet_only"
            # The Decisions in Effect table reads derived.decisions; recompute as the build does.
            ctx.data["derived"] = _derive(ctx.data["profile"], ctx.data["identity"], ctx.data["host"], [])
        self.assertFollows("production/02-edit.md.j2", m,
                           ["This profile does not let you change the author's file at all",
                            "Leave `output/<slug>/draft.md` byte for byte as you found it.",
                            "This profile applies nothing in place."],
                           ["FIX <n>: line <L>:", "lets you correct mechanical items in place"])
        self.assertFollows("production/00-orchestrator.md.j2", m, ["`edit.apply_mode`: `\"sheet_only\"`"],
                           ["`edit.apply_mode`: `\"mechanical_inline\"`"])

    def test_edit_mechanical_categories(self):
        """Dropping a mechanical category moves it off the inline path."""
        def m(ctx):
            ctx.data["profile"]["edit"]["mechanical"] = ["em_dashes"]
        self.assertFollows("production/02-edit.md.j2", m,
                           ["correct mechanical items in place: em dashes"],
                           ["**Spelling.**", "**Subhead title case.**", "**Mid-prose bold.**"])

    def test_edit_sheet_file_name(self):
        """The sheet's filename is config, and reaches every step that names it."""
        def m(ctx):
            ctx.data["profile"]["edit"]["sheet_file"] = "fix-list.md"
        for t in ("production/02-edit.md.j2", "production/00-orchestrator.md.j2"):
            self.assertFollows(t, m, ["fix-list.md"], ["edit-sheet.md"])

    def test_human_draft_gate_resume_step(self):
        """The gate names the resume step from config, not from a typed number."""
        def m(ctx):
            ctx.data["profile"]["gates"]["human_draft"]["draft_file"] = "my-draft.md"
        self.assertFollows("production/00-orchestrator.md.j2", m,
                           ["output/YYYY-MM-DD-<slug>/my-draft.md"], [])

    def test_human_draft_gate_off_removes_the_halt(self):
        """With the gate disabled the run does not halt, and says nothing about halting."""
        def m(ctx):
            ctx.data["profile"]["gates"]["human_draft"]["enabled"] = False
        self.assertFollows("production/00-orchestrator.md.j2", m,
                           ["## STEP 1c: SPINE"],
                           ["## HUMAN DRAFT GATE", "RUN PAUSED: AWAITING DRAFT",
                            "The run has two legs"])

    def test_sample_size_labels(self):
        def m(ctx):
            ctx.data["profile"]["empirical"]["sample_size_labels"]["meaningful"] = 30
        self.assertFollows("discovery/3-performance.md.j2", m, ["30 or more may be called"], ["20 or more may be called"])

    def test_cross_link_total_max(self):
        def m(ctx):
            ctx.data["profile"]["cross_links"]["total_max"] = 9
        self.assertFollows("production/01c-spine.md.j2", m, ["at most 9 inline links in total"], ["at most 7 inline links in total"])
        self.assertFollows("production/02-edit.md.j2", m, ["9 total"], ["7 total"])


# ---------------------------------------------------------------------------
# 4. ADR-011: the corpus tool is acceleration, never the only path.

FALLBACK_MARKERS = ("UNAVAILABLE on this host", "by hand")
CODE_EXEC_FALLBACK = "**CODE EXECUTION UNAVAILABLE on this host.**"
TOOL = "corpus_tools.py"


def _instructs_running(line):
    """A line that tells the reader to run the tool, as opposed to naming what it does."""
    return bool(re.search(r"python3?\s+\S*corpus_tools\.py|\b(run|Run|execute|Execute)\b[^.]*corpus_tools\.py", line))


class TestNoToolOnlyPath(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.generic, cls.desktop = {}, {}
        for name in ("production", "discovery"):
            for step in PIPELINES[name].values():
                cls.generic[step.template] = _render(step.template, host="generic-chat")
                cls.desktop[step.template] = _render(step.template)

    def test_every_tool_line_has_a_manual_fallback(self):
        bad = []
        for template, text in self.generic.items():
            for n, line in enumerate(text.splitlines(), 1):
                if TOOL not in line or any(mk in line for mk in FALLBACK_MARKERS):
                    continue
                # A descriptive mention ("corpus_tools.py lint cross-checks them") is allowed
                # only if it does not instruct running the tool and the same step renders the
                # code-execution fallback.
                if _instructs_running(line) or CODE_EXEC_FALLBACK not in text:
                    bad.append(f"{template}:{n}: {line.strip()[:160]}")
        self.assertEqual(bad, [])

    def test_every_step_that_calls_the_tool_renders_the_fallback(self):
        callers = [t for t, text in self.desktop.items() if "python3 tools/corpus_tools.py" in text]
        self.assertTrue(callers, "the desktop host renders no tool call, so the fallback test would be vacuous")
        for t in callers:
            self.assertIn(CODE_EXEC_FALLBACK, self.generic[t], f"{t} calls the tool but renders no manual path for generic-chat")

    def test_generic_host_has_no_bare_tool_call(self):
        for t, text in self.generic.items():
            for line in text.splitlines():
                if line.strip().startswith("python3 tools/corpus_tools.py"):
                    self.fail(f"{t}: bare tool call on a host without code execution: {line.strip()}")


if __name__ == "__main__":
    unittest.main()
