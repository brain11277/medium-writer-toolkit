"""Lint checks (build prompt, BUILD, LINT, TEST section). Errors fail the build; warnings do not.

1. unresolved template syntax, TODO( or REPLACE_ME in dist/
2. identity leaks in tracked files and dist/ (ADR-023: gitignored local denylist)
3. platform names or platform.id in template control flow
4. host capability conditionals without an else fallback
5. dangling references (checked while loading and rendering; surfaced here)
6. orphan config keys no template reads (warning)
7. em dashes outside the configured exceptions
8. vocabulary: prose describing the assistant writing the article (kit/vocabulary.txt)
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, List, Optional, Set

from . import ROOT
from .config import ConfigError, discover, leaf_paths, load_context, load_yaml
from .render import DIST, TEMPLATES, render_profile

EM_DASH = "\u2014"  # written as an escape so this file passes its own check

# Identity fields whose values identify a person or account (ADR-023).
IDENTIFYING_KEYS = {
    "name", "short_name", "email", "owner_email", "slug", "folder_id", "folder_name", "path",
    "title_prefix", "tagline", "abbreviation", "type_token", "token", "term",
    "article_form", "short_form", "follow_line", "successor_line",
}
IDENTIFYING_PARENTS = {"handles", "hashtags"}
MIN_TOKEN = 4

GENERIC_PATTERNS = [
    ("email address", re.compile(r"[A-Za-z0-9._%+-]+@(?!example\.(?:com|org|net)\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("document-store ID", re.compile(r"\b1[A-Za-z0-9_-]{27,43}\b")),
]
# The license files name the copyright holder on purpose: a licensor is a legal
# requirement, and a copyright line is not the biographical detail the scan exists to catch.
IGNORED_FOR_LEAKS = {"identity.local.yaml", "denylist.local.txt", "lineage-denylist.txt",
                     "LICENSE.md", "COMMERCIAL-LICENSE.md"}


@dataclass
class Finding:
    check: str
    severity: str  # error | warn
    where: str
    message: str

    def __str__(self) -> str:
        return f"[{self.severity.upper()}] {self.check}: {self.where}: {self.message}"


# ---------------------------------------------------------------------------
# Helpers

def tracked_files() -> List[Path]:
    """Files git tracks or would track (cached plus untracked, minus ignored)."""
    try:
        out = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "--cached", "--others", "--exclude-standard"],
            check=True, capture_output=True, text=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    return [ROOT / line for line in out.splitlines() if line and (ROOT / line).is_file()]


def dist_files(root: Path = DIST) -> List[Path]:
    return [p for p in root.rglob("*") if p.is_file() and p.name not in (".gitkeep", ".lintmeta.json")]


def _read(path: Path) -> Optional[str]:
    try:
        return path.read_text()
    except (UnicodeDecodeError, OSError):
        return None


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def identity_denylist() -> List[str]:
    """Identifying strings from gitignored sources only."""
    values: Set[str] = set()

    def walk(node: Any, key: str = "", parent: str = "") -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                walk(v, k, key)
        elif isinstance(node, list):
            for v in node:
                walk(v, key, parent)
        elif isinstance(node, str):
            if key in IDENTIFYING_KEYS or key in IDENTIFYING_PARENTS or parent in IDENTIFYING_PARENTS:
                values.add(node.strip())

    local = ROOT / "identity.local.yaml"
    if local.exists():
        # author.short_name covers a first name travelling alone. Other name parts are not
        # split out: a surname that is also an ordinary word would flag ordinary prose. Add
        # such a token to denylist.local.txt if it genuinely never appears otherwise.
        walk(load_yaml(local))
    extra = ROOT / "denylist.local.txt"
    if extra.exists():
        values.update(line.strip() for line in extra.read_text().splitlines() if line.strip() and not line.startswith("#"))
    # Tracked, and deliberately generic: phrases that would reveal where this repo came
    # from. Anything specific stays in the gitignored file above.
    lineage = ROOT / "lineage-denylist.txt"
    if lineage.exists():
        values.update(line.strip() for line in lineage.read_text().splitlines() if line.strip() and not line.startswith("#"))
    return sorted(v for v in values if len(v) >= MIN_TOKEN)


# ---------------------------------------------------------------------------
# Checks

def check_unresolved(files: Iterable[Path]) -> List[Finding]:
    out = []
    for path in files:
        text = _read(path)
        if text is None:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            for token in ("{{", "{%", "{#", "TODO(", "REPLACE_ME"):
                if token in line:
                    out.append(Finding("unresolved", "error", f"{_rel(path)}:{n}", f"'{token}' survived rendering"))
    return out


def check_identity(files: Iterable[Path]) -> List[Finding]:
    out = []
    deny = identity_denylist()
    # The warning keys off the gitignored identity sources, not off the combined list. The
    # tracked lineage denylist is never empty, so testing `deny` would silently stop warning
    # a clone that has no identity values to check against at all.
    if not (ROOT / "identity.local.yaml").exists() and not (ROOT / "denylist.local.txt").exists():
        out.append(Finding("identity", "warn", "(config)",
                           "no identity.local.yaml or denylist.local.txt: only generic patterns "
                           "and the lineage denylist were checked"))
    # A single word matches only as a whole word ("Rain" must not hit "Constraints");
    # anything with spaces or punctuation matches as a substring.
    patterns = [
        re.compile(rf"\b{re.escape(d)}\b" if re.fullmatch(r"\w+", d) else re.escape(d), re.I)
        for d in deny
    ]
    for path in files:
        if path.name in IGNORED_FOR_LEAKS:
            continue
        text = _read(path)
        if text is None:
            continue
        for pat in patterns:
            m = pat.search(text)
            if m:
                n = text[: m.start()].count("\n") + 1
                out.append(Finding("identity", "error", f"{_rel(path)}:{n}", "matches an identity denylist value"))
        for label, pattern in GENERIC_PATTERNS:
            for m in pattern.finditer(text):
                if label == "document-store ID":
                    token_start = max(text.rfind(" ", 0, m.start()), text.rfind("\n", 0, m.start())) + 1
                    in_url = "://" in text[token_start:m.start()]
                    mixed = re.search(r"[A-Z]", m.group(0)) and re.search(r"[a-z]", m.group(0))
                    if in_url or not mixed:
                        continue  # a public URL's path, or not ID-shaped
                n = text[: m.start()].count("\n") + 1
                out.append(Finding("identity", "error", f"{_rel(path)}:{n}", f"looks like a real {label}"))
    return out


_TAG = re.compile(r"{%-?\s*(.*?)\s*-?%}", re.S)


def check_platform_branching() -> List[Finding]:
    out = []
    names: Set[str] = set()
    for pid, path in discover("platform").items():
        names.add(pid.lower())
        data = load_yaml(path)
        if isinstance(data, dict) and data.get("display_name"):
            names.add(str(data["display_name"]).lower())
    for path in sorted(TEMPLATES.rglob("*.j2")):
        text = path.read_text()
        for m in _TAG.finditer(text):
            tag = m.group(1)
            if not re.match(r"(if|elif)\b", tag):
                continue
            n = text[: m.start()].count("\n") + 1
            if re.search(r"\b(platform|archive|channel)\w*\s*(\.|\[')id\b", tag):
                out.append(Finding("platform-branch", "error", f"{_rel(path)}:{n}", "branches on a platform id; use a feature flag"))
            for lit in re.findall(r"['\"]([^'\"]+)['\"]", tag):
                if lit.lower() in names:
                    out.append(Finding("platform-branch", "error", f"{_rel(path)}:{n}", f"platform name '{lit}' in control flow"))
    return out


def check_capability_fallbacks() -> List[Finding]:
    """Every {% if host.capabilities.X %} needs an {% else %} at its own nesting level."""
    out = []
    for path in sorted(TEMPLATES.rglob("*.j2")):
        text = path.read_text()
        stack: List[dict] = []
        for m in _TAG.finditer(text):
            tag = m.group(1)
            word = tag.split()[0] if tag.split() else ""
            if word == "if":
                stack.append({"cap": "host.capabilities" in tag, "else": False, "line": text[: m.start()].count("\n") + 1})
            elif word == "else" and stack:
                stack[-1]["else"] = True
            elif word == "endif" and stack:
                block = stack.pop()
                if block["cap"] and not block["else"]:
                    out.append(Finding("capability-fallback", "error", f"{_rel(path)}:{block['line']}",
                                       "host capability branch has no {% else %} manual fallback"))
    return out


VOCABULARY_FILE = ROOT / "kit" / "vocabulary.txt"
# vocabulary.txt holds the banned phrases; test_vocabulary.py holds examples of them.
# Both would flag themselves, the way the identity denylist would.
IGNORED_FOR_VOCABULARY = {"vocabulary.txt", "test_vocabulary.py", "CHANGELOG.md"}


def _vocabulary_rules() -> tuple:
    """(allow, ban) regex lists from kit/vocabulary.txt. Phrases, never bare words."""
    allow, ban = [], []
    text = _read(VOCABULARY_FILE)
    if text is None:
        return allow, ban
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("allow:"):
            allow.append(re.compile(line[len("allow:"):].strip(), re.I))
        else:
            ban.append(re.compile(line, re.I))
    return allow, ban


def check_vocabulary(files: Iterable[Path]) -> List[Finding]:
    """The assistant edits; it never writes the article. Catch prose that says otherwise."""
    allow, ban = _vocabulary_rules()
    out = []
    if not ban:
        return out
    for path in files:
        if path.name in IGNORED_FOR_VOCABULARY:
            continue
        text = _read(path)
        if text is None:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            if any(a.search(line) for a in allow):
                continue
            for rx in ban:
                hit = rx.search(line)
                if hit:
                    out.append(Finding("vocabulary", "error", f"{_rel(path)}:{n}",
                                       f"describes the assistant writing the article: {hit.group(0)!r}"))
                    break
    return out


def check_em_dashes(files: Iterable[Path], exempt_substrings: List[str], exempt_blocks: List[str]) -> List[Finding]:
    out = []
    for path in files:
        text = _read(path)
        if text is None or EM_DASH not in text:
            continue
        in_block = False
        for n, line in enumerate(text.splitlines(), 1):
            if line.startswith("## "):
                in_block = any(line.startswith(h) for h in exempt_blocks)
            if EM_DASH not in line or in_block:
                continue
            if any(s and s in line for s in exempt_substrings):
                continue
            if re.match(r"\s*separator:", line):
                continue  # config that defines the one permitted separator
            out.append(Finding("em-dash", "error", f"{_rel(path)}:{n}", "em dash outside the configured exceptions"))
    return out


# Keys read by the loader, the docs generator or people, never by templates.
_NOT_TEMPLATE_KEYS = (
    re.compile(r"\.citations\[\]"),                          # docs/09-citations.md
    re.compile(r"^profile\.(id|display_name|description|platform|domain|host|identity_ref|notes)$"),
    re.compile(r"^profile\.distribution_channels$"),         # loader builds the channels view
    re.compile(r"^profile\.archive\.platform$"),             # loader builds the archive view
    re.compile(r"^profile\.empirical\..*\.(status|note|sample_size|as_of|source_file)$"),
    re.compile(r"^profile\.empirical\.as_of$"),
    re.compile(r"^profile\.empirical\..*\.value(\..*)?$"),   # applied only when measured (ADR-006)
    re.compile(r"^(domain|platforms\.[^.]+)\.(id|kind|display_name|description|notes)$"),
    re.compile(r"\.rotation\.axes\[\]\.pool_ref$"),          # resolved by the loader
)


def check_orphans(read: Set[str], sources: dict) -> List[Finding]:
    """sources maps a label (e.g. 'profile:example-medium') to (tracking root, config)."""
    out = []
    for label, (root, value) in sorted(sources.items()):
        for leaf in sorted(leaf_paths(value, root)):
            if any(p.search(leaf) for p in _NOT_TEMPLATE_KEYS):
                continue
            if leaf not in read:
                out.append(Finding("orphan-config", "warn", f"{label} {leaf}", "no template reads this key"))
    return out


# ---------------------------------------------------------------------------
# Driver

def run_lint(profile_ids: Optional[List[str]] = None, host_ids: Optional[List[str]] = None) -> List[Finding]:
    findings: List[Finding] = []
    profiles = profile_ids or list(discover("profile"))
    hosts = host_ids or list(discover("host"))

    read: Set[str] = set()
    sources: dict = {}
    rendered_dirs: List[Path] = []
    exempt_sub: Set[str] = set()
    exempt_blocks: Set[str] = set()

    for pid in profiles:
        for hid in hosts:
            try:
                ctx = load_context(pid, host_override=hid)
            except ConfigError as exc:
                findings.extend(Finding("dangling-reference", "error", f"{pid}/{hid}", m) for m in exc.messages)
                continue
            result = render_profile(ctx)
            findings.extend(Finding("dangling-reference", "error", f"{pid}/{hid}", e) for e in result["errors"])
            read |= ctx.tracker.read
            for root in ("profile", "domain"):
                sources[f"{root}:{ctx.data[root]['id']}"] = (root, ctx.sources[root])
            for plat_id, plat in ctx.data["platforms_by_id"].items():
                sources[f"platform:{plat_id}"] = (f"platforms.{plat_id}", plat)
            rendered_dirs.append(result["dir"])
            meta = json.loads((result["dir"] / ".lintmeta.json").read_text())
            exempt_sub |= set(meta["em_dash_exempt_substrings"])
            exempt_blocks |= set(meta["em_dash_exempt_block_headers"])

    rendered = [f for d in rendered_dirs for f in dist_files(d)]
    findings += check_unresolved(rendered)
    findings += check_identity(tracked_files() + rendered)
    findings += check_platform_branching()
    findings += check_capability_fallbacks()
    findings += check_vocabulary(tracked_files() + rendered)
    findings += check_em_dashes(tracked_files() + rendered, sorted(exempt_sub), sorted(exempt_blocks))
    findings += check_orphans(read, sources)
    return findings
