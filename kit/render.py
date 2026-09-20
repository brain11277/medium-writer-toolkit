"""Jinja2 environment and pipeline rendering.

StrictUndefined is the most important setting in the kit: a missing variable is a build
failure, never a silent empty string.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List

import traceback

from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateError, TemplateNotFound

from . import ROOT
from .config import Context
from .filters import FILTERS
from .steps import PIPELINES, RUNTIME_TEMPLATES, enabled_steps

TEMPLATES = ROOT / "templates"
DIST = ROOT / "dist"
RUNTIME_TOOLS = ROOT / "kit" / "runtime"


class KitEnvironment(Environment):
    """Dict keys win over dict methods, so `category.values` reads the config key."""

    def getattr(self, obj: Any, attribute: str) -> Any:
        if isinstance(obj, dict):
            try:
                return obj[attribute]
            except KeyError:
                pass
        return super().getattr(obj, attribute)


def make_env() -> Environment:
    env = KitEnvironment(
        loader=FileSystemLoader(str(TEMPLATES)),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
        autoescape=False,
    )
    env.filters.update(FILTERS)
    return env


def out_dir_for(ctx: Context, out_root: Path) -> Path:
    return out_root / ctx.data["profile"]["id"] / ctx.data["host"]["id"]


CLEANABLE_ROOTS = (DIST, ROOT / "tests" / "golden")


def _safe_clean(path: Path, extra_root: Path = None) -> None:
    """Remove a previous render, but only strictly inside dist/, tests/golden/, or the
    output root the operator named with --out."""
    resolved = path.resolve()
    roots = CLEANABLE_ROOTS + ((extra_root,) if extra_root else ())
    if not any(r.resolve() in resolved.parents for r in roots):
        raise RuntimeError(f"refusing to clean {resolved}: outside dist/ and tests/golden/")
    if resolved.exists():
        shutil.rmtree(resolved)


def _state_schema(env: Environment, variables: Dict[str, Any], template: str, name: str) -> Any:
    """A schema block a state template exports as a top-level {% set %} (single source)."""
    try:
        return getattr(env.get_template(f"state/{template}").make_module(variables), name, None)
    except TemplateNotFound:
        return None


def corpus_tools_config(env: Environment, variables: Dict[str, Any], ctx: Context, has_stoplist: bool) -> Dict[str, Any]:
    """tools/corpus_tools.config.json: everything operator-specific the runtime tool reads (ADR-011)."""
    profile, identity, platform = ctx.data["profile"], ctx.data["identity"], ctx.data["platform"]
    paths = profile["paths"]
    tools_depth = len([p for p in paths.get("tools", "tools/").split("/") if p])
    series_tokens = {s["id"]: s["type_token"] for s in identity.get("series", [])}
    urls = platform.get("urls") or {}
    hex_id = re.fullmatch(r"(\d+) hexadecimal characters", str(urls.get("article_id_format", "")))
    routing = profile.get("publication_routing") or {}
    return {
        "root": "/".join([".."] * tools_depth) or ".",
        "paths": {
            "state": paths["state"],
            "output": paths["output"],
            "discovery_output": paths.get("discovery_output"),
            "backups": paths["state"] + "archive/",
        },
        "files": {
            "corpus_full": "corpus-full.md", "corpus": "corpus.md", "spent_evidence": "spent-evidence.md",
            "published_index": "published-index.md", "topic_queue": "topic-queue.md", "aliases": "corpus-aliases.tsv",
        },
        "stoplist": "stoplist.txt" if has_stoplist else None,
        "article_types": [series_tokens.get(t.get("series_ref"), t["id"]) for t in profile.get("article_types", [])],
        "publications": [p["token"] for p in identity.get("publications", [])],
        "external_form_prefix": (routing.get("output_form", "").split("<")[0] or None)
        if profile["features"].get("external_routing") else None,
        "article_id": {
            "pattern": "[0-9a-f]{%s}" % hex_id.group(1) if hex_id else None,
            "url": urls.get("canonical"),
        },
        "published_index": _state_schema(env, variables, "published-index.md.j2", "index_schema"),
        "commitment": _state_schema(env, variables, "published-index.md.j2", "commitment_schema"),
        "topic_queue": _state_schema(env, variables, "topic-queue.md.j2", "queue_schema"),
        "corpus": _state_schema(env, variables, "corpus-full.md.j2", "corpus_schema"),
    }


def render_profile(ctx: Context, out_root: Path = DIST) -> Dict[str, Any]:
    """Render every enabled pipeline for one profile and host. Returns a result summary."""
    env = make_env()
    variables = ctx.tracked()
    target = out_dir_for(ctx, out_root)
    _safe_clean(target, out_root)
    target.mkdir(parents=True)

    written: List[str] = []
    errors: List[str] = []
    skipped: List[str] = []

    def render_to(template: str, dest: Path, required: bool) -> None:
        try:
            tmpl = env.get_template(template)
        except TemplateNotFound:
            (errors if required else skipped).append(f"template not found: templates/{template}")
            return
        try:
            text = tmpl.render(**variables)
        except TemplateError as exc:
            # StrictUndefined at work: name the template and line instead of a traceback.
            line = next((f.lineno for f in reversed(traceback.extract_tb(exc.__traceback__))
                         if f.filename.endswith(".j2")), None)
            errors.append(f"templates/{template}{f':{line}' if line else ''}: {exc}")
            return
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text)
        written.append(str(dest.relative_to(target)))

    profile = ctx.data["profile"]
    for name in PIPELINES:
        for step in enabled_steps(name, [str(s) for s in profile["pipeline"].get(name, [])]):
            render_to(step.template, target / name / step.output, required=True)

    for template, output in RUNTIME_TEMPLATES.items():
        render_to(template, target / output, required=False)

    state_dir = TEMPLATES / "state"
    if state_dir.is_dir():
        for tpl in sorted(state_dir.glob("*.j2")):
            render_to(f"state/{tpl.name}", target / "state-template" / tpl.name[:-3], required=False)

    tool = RUNTIME_TOOLS / "corpus_tools.py"
    if profile["features"].get("corpus") and tool.exists():
        (target / "tools").mkdir(exist_ok=True)
        shutil.copy2(tool, target / "tools" / tool.name)
        written.append("tools/corpus_tools.py")
        stoplist = ROOT / ((ctx.data["domain"].get("corpus") or {}).get("stoplist_file") or "-")
        if stoplist.is_file():
            shutil.copy2(stoplist, target / "tools" / "stoplist.txt")
            written.append("tools/stoplist.txt")
        cfg = corpus_tools_config(env, variables, ctx, stoplist.is_file())
        (target / "tools" / "corpus_tools.config.json").write_text(json.dumps(cfg, indent=2) + "\n")
        written.append("tools/corpus_tools.config.json")

    meta = {
        "profile": profile["id"],
        "host": ctx.data["host"]["id"],
        "em_dash_exempt_substrings": [s["title_prefix"].strip() for s in ctx.data["identity"].get("series", [])],
        "em_dash_exempt_block_headers": ["## Related Reading"],
    }
    (target / ".lintmeta.json").write_text(json.dumps(meta, indent=2) + "\n")

    return {"dir": target, "written": written, "errors": errors, "skipped": skipped}
