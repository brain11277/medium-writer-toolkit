"""Step registry: which template renders each step, and the handoffs between steps.

A profile's `pipeline:` lists step ids. The orchestrator of each pipeline is implied and
always rendered when the pipeline has any steps. Handoffs drive the dangling-reference
lint: a required input must be produced by an earlier enabled step.

`num` is the step number as rendered prose uses it ("1b"), `artifact` is the file the step
writes into the run folder, and `short` is its label in run-status.md.

Step 02 is the one step whose artifact it does not create: `draft.md` is the author's file,
written by hand between step 01c and step 02, and step 02 normalises and corrects it in
place. Step 02 also writes a second file, the edit sheet, which this inventory does not
model because a step carries one artifact; templates reach it through
`profile.edit.sheet_file`.
"""

from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class Step:
    id: str
    template: str
    output: str
    title: str
    num: str = ""
    artifact: str = ""
    short: str = ""
    produces: Tuple[str, ...] = ()
    requires: Tuple[str, ...] = ()
    optional: Tuple[str, ...] = ()

    def as_dict(self) -> dict:
        d = asdict(self)
        for k in ("produces", "requires", "optional"):
            d[k] = list(d[k])
        return d


P = "production/"
D = "discovery/"

PIPELINES: Dict[str, Dict[str, Step]] = {
    "production": {
        "00": Step("00", P + "00-orchestrator.md.j2", "00-orchestrator.md", "Orchestrator"),
        "01": Step("01", P + "01-research.md.j2", "01-research.md", "Research", "1", "research.md", "research",
                   produces=("research",)),
        "01b": Step("01b", P + "01b-archive-scan.md.j2", "01b-archive-scan.md", "Archive Scan", "1b", "archive-scan.md", "archive-scan",
                    produces=("archive_scan_brief",), requires=("research",)),
        "01c": Step("01c", P + "01c-spine.md.j2", "01c-spine.md", "Spine", "1c", "spine.md", "spine",
                    produces=("spine",), requires=("research",), optional=("archive_scan_brief",)),
        "02": Step("02", P + "02-edit.md.j2", "02-edit.md", "Editor", "2", "draft.md", "draft",
                   produces=("draft", "positions_digest"), requires=("spine", "research"), optional=("archive_scan_brief",)),
        "03": Step("03", P + "03-titles-seo.md.j2", "03-titles-seo.md", "Titles and SEO", "3", "titles.md", "titles",
                   produces=("titles",), requires=("draft",)),
        "04": Step("04", P + "04-images.md.j2", "04-images.md", "Images", "4", "images.md", "images",
                   produces=("images", "rotation_row"), requires=("draft",)),
        "05": Step("05", P + "05-tags.md.j2", "05-tags.md", "Tags", "5", "tags.md", "tags",
                   produces=("tags",), requires=("draft",)),
        "06": Step("06", P + "06-distribution.md.j2", "06-distribution.md", "Distribution", "6", "social.md", "social",
                   produces=("social",), requires=("draft",), optional=("rotation_row", "images")),
        "07": Step("07", P + "07-audit.md.j2", "07-audit.md", "Audit", "7", "audit.md", "audit",
                   produces=("audit",), requires=("draft",),
                   optional=("research", "positions_digest", "titles", "images", "tags", "social")),
        "08": Step("08", P + "08-archive.md.j2", "08-archive.md", "Archive Document", "8", "archive-doc.md", "archive-doc",
                   produces=("archive_doc",), requires=("draft",), optional=("titles", "images", "tags", "social")),
    },
    "discovery": {
        "0": Step("0", D + "00-orchestrator.md.j2", "00-orchestrator.md", "Discovery Orchestrator"),
        "1": Step("1", D + "1-input.md.j2", "1-input.md", "Input", "1", "step-1-input.md", "input",
                  produces=("discovery_input",)),
        "2": Step("2", D + "2-archive-gap.md.j2", "2-archive-gap.md", "Archive Gap", "2", "step-2-archive.md", "archive-gap",
                  produces=("archive_gap",), requires=("discovery_input",)),
        "3": Step("3", D + "3-performance.md.j2", "3-performance.md", "Performance", "3", "step-3-performance.md", "performance",
                  produces=("performance",), requires=("discovery_input",)),
        "4": Step("4", D + "4-market.md.j2", "4-market.md", "Market", "4", "step-4-market.md", "market",
                  produces=("market",), requires=("discovery_input",), optional=("archive_gap",)),
        "5": Step("5", D + "5-verdict.md.j2", "5-verdict.md", "Verdict", "5", "step-5-verdict.md", "verdict",
                  produces=("verdict",), requires=("discovery_input",), optional=("archive_gap", "performance", "market")),
        "6": Step("6", D + "6-kickoff.md.j2", "6-kickoff.md", "Kickoff", "6", "step-6-kickoff.md", "kickoff",
                  produces=("kickoff",), requires=("verdict",)),
    },
    "remediation": {
        "00": Step("00", "remediation/00-remediation.md.j2", "00-remediation.md", "Remediation"),
    },
}

ORCHESTRATOR_ID = {"production": "00", "discovery": "0", "remediation": "00"}

RUNTIME_TEMPLATES = {
    "runtime/RUNBOOK.md.j2": "RUNBOOK.md",
    "runtime/INVOCATION.md.j2": "INVOCATION.md",
    "runtime/STATE-README.md.j2": "STATE-README.md",
    "runtime/SETUP-PROMPT.md.j2": "SETUP-PROMPT.md",
}


def enabled_steps(pipeline: str, step_ids: List[str]) -> List[Step]:
    """Orchestrator first, then the listed steps in registry order."""
    registry = PIPELINES[pipeline]
    if not step_ids:
        return []
    orch = ORCHESTRATOR_ID[pipeline]
    wanted = set(step_ids) | {orch}
    return [s for sid, s in registry.items() if sid in wanted]


def handoff_errors(pipeline: str, step_ids: List[str]) -> List[str]:
    errors: List[str] = []
    registry = PIPELINES[pipeline]
    for sid in step_ids:
        if sid not in registry:
            errors.append(f"pipeline.{pipeline}: unknown step '{sid}' (known: {', '.join(registry)})")
    produced: set = set()
    for step in enabled_steps(pipeline, [s for s in step_ids if s in registry]):
        for need in step.requires:
            if need not in produced:
                errors.append(
                    f"pipeline.{pipeline}: step {step.id} ({step.title}) requires '{need}', "
                    f"which no earlier enabled step produces"
                )
        produced.update(step.produces)
    return errors
