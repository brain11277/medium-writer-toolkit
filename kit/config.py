"""Load, validate, cross-check and assemble the render context for one profile and host.

The four axes are profile, platform, domain and host, plus identity (ADR-027). Social
channels and the archive store are platform files; the context exposes them as the views
`channels` and `archive`. Values the build computes live under `derived` (ADR-007).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

import yaml

from . import ROOT
from .steps import PIPELINES, enabled_steps, handoff_errors
from .validate import decision_points, load_schema, validate

AXIS_DIRS = {
    "profile": ROOT / "profiles",
    "platform": ROOT / "platforms",
    "domain": ROOT / "domains",
    "host": ROOT / "hosts",
}


class ConfigError(Exception):
    """Raised with a list of messages; the CLI prints them and exits non-zero."""

    def __init__(self, messages: List[str]):
        self.messages = messages
        super().__init__("\n".join(messages))


def _read_yaml(path: Path) -> Any:
    try:
        return yaml.safe_load(path.read_text()) or {}
    except yaml.YAMLError as exc:
        raise ConfigError([f"{path.relative_to(ROOT)}: YAML error: {exc}"])


def _merge(base: Any, extra: Any, where: str, errors: List[str]) -> Any:
    """Deep-merge a fragment into a config. A key set to different values in two places is an error."""
    if isinstance(base, dict) and isinstance(extra, dict):
        out = dict(base)
        for k, v in extra.items():
            if k == "citations" and isinstance(base.get(k), list) and isinstance(v, list):
                out[k] = base[k] + v  # a fragment cites the claims it adds
            else:
                out[k] = _merge(base[k], v, f"{where}.{k}", errors) if k in base else v
        return out
    if base != extra:
        errors.append(f"{where}: set to different values in the base file and a fragment")
    return base


def load_yaml(path: Path) -> Any:
    """Load a config file plus any fragments in a sibling '<stem>.d/' directory.

    Fragments let a large config be split by area. A key may appear in only one place
    (or with the same value); a conflicting value fails the build rather than silently
    overriding.
    """
    data = _read_yaml(path)
    frag_dir = path.with_suffix(".d")
    if frag_dir.is_dir() and isinstance(data, dict):
        errors: List[str] = []
        for frag in sorted(frag_dir.glob("*.yaml")):
            data = _merge(data, _read_yaml(frag), f"{frag.relative_to(ROOT)}", errors)
        if errors:
            raise ConfigError(errors)
    return data


def discover(axis: str) -> Dict[str, Path]:
    """Map id to file for every config of an axis, skipping _template.yaml."""
    folder = AXIS_DIRS[axis]
    if not folder.is_dir():
        return {}
    return {p.stem: p for p in sorted(folder.glob("*.yaml")) if not p.name.startswith("_")}


def validate_file(axis: str, path: Path) -> List[str]:
    data = load_yaml(path)
    rel = path.relative_to(ROOT)
    errors = [f"{rel}: {e}" for e in validate(data, load_schema(axis))]
    if isinstance(data, dict) and data.get("id") not in (None, path.stem):
        errors.append(f"{rel}: id '{data.get('id')}' does not match file name '{path.stem}'")
    return errors


def validate_all() -> List[str]:
    """Schema-check every config file on disk without rendering."""
    errors: List[str] = []
    for axis in AXIS_DIRS:
        for path in discover(axis).values():
            errors.extend(validate_file(axis, path))
    for ident in (ROOT / "identity.example.yaml", ROOT / "identity.local.yaml"):
        if ident.exists():
            errors.extend(f"{ident.name}: {e}" for e in validate(load_yaml(ident), load_schema("identity")))
    return errors


# ---------------------------------------------------------------------------
# Access tracking, for the orphan-config lint.

class Tracker:
    def __init__(self) -> None:
        self.read: Set[str] = set()


class TrackedDict(dict):
    """A dict that records every key path a template reads."""

    def __init__(self, data: dict, path: str, tracker: Tracker):
        super().__init__(data)
        self._path = path
        self._tracker = tracker

    def _child(self, key: Any, value: Any) -> Any:
        return track(value, f"{self._path}.{key}", self._tracker)

    def __getitem__(self, key: Any) -> Any:
        value = super().__getitem__(key)
        self._tracker.read.add(f"{self._path}.{key}")
        return self._child(key, value)

    def get(self, key: Any, default: Any = None) -> Any:
        if key in self:
            return self[key]
        return default

    def items(self):  # type: ignore[override]
        return [(k, self[k]) for k in super().keys()]

    def values(self):  # type: ignore[override]
        return [self[k] for k in super().keys()]


class TrackedList(list):
    def __init__(self, data: list, path: str, tracker: Tracker):
        super().__init__(track(v, f"{path}[]", tracker) for v in data)
        tracker.read.add(path)


def track(value: Any, path: str, tracker: Tracker) -> Any:
    if isinstance(value, TrackedDict) or isinstance(value, TrackedList):
        return value
    if isinstance(value, dict):
        return TrackedDict(value, path, tracker)
    if isinstance(value, list):
        return TrackedList(value, path, tracker)
    return value


def leaf_paths(value: Any, path: str) -> Set[str]:
    """Every scalar-or-scalar-list path in a config tree, with list indices as []."""
    if isinstance(value, dict):
        out: Set[str] = set()
        for k, v in value.items():
            out |= leaf_paths(v, f"{path}.{k}")
        return out or {path}
    if isinstance(value, list) and any(isinstance(v, dict) for v in value):
        out = set()
        for v in value:
            out |= leaf_paths(v, f"{path}[]")
        return out
    return {path}


# ---------------------------------------------------------------------------
# Context assembly.

@dataclass
class Context:
    data: Dict[str, Any]
    tracker: Tracker = field(default_factory=Tracker)
    sources: Dict[str, Any] = field(default_factory=dict)  # untracked originals, by tracking root

    def tracked(self) -> Dict[str, Any]:
        """The render context with config axes wrapped for access tracking."""
        out = dict(self.data)
        for root, value in self.sources.items():
            if root.startswith("platforms."):
                continue
            out[root] = track(value, root, self.tracker)
        platforms = {pid: track(p, f"platforms.{pid}", self.tracker) for pid, p in self.data["platforms_by_id"].items()}
        out["platforms_by_id"] = platforms
        out["platform"] = platforms[self.data["platform"]["id"]]
        out["channels"] = [platforms[c["id"]] for c in self.data["channels"]]
        out["archive"] = platforms[self.data["archive"]["id"]] if self.data["archive"] else None
        return out


def _get_path(obj: Any, dotted: str) -> Any:
    cur = obj
    for part in dotted.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return _MISSING
        cur = cur[part]
    return cur


_MISSING = object()


def _decision_applies(key: str, profile: dict, host: dict) -> bool:
    """A decision key is required only where the thing it governs is in use."""
    if key.startswith(("discovery.", "metrics.", "budgets.discovery", "empirical.sample_size_labels")):
        return bool(profile.get("pipeline", {}).get("discovery"))
    if key == "archive.replace_predecessor":
        return bool(host.get("capabilities", {}).get("archive_trash")) and profile.get("archive", {}).get("kind") == "connector_folder"
    if key == "handoffs.research_to_archive_scan.required_fields" or key == "handoffs.research_to_archive_scan.on_missing":
        return "01b" in profile.get("pipeline", {}).get("production", [])
    if key == "budgets.archive_scan":
        return "01b" in profile.get("pipeline", {}).get("production", [])
    if key.startswith("edit."):
        return "02" in profile.get("pipeline", {}).get("production", [])
    if key.startswith("gates.human_draft"):
        return "01c" in profile.get("pipeline", {}).get("production", [])
    return True


def _derive(profile: dict, identity: dict, host: dict, errors: List[str]) -> Dict[str, Any]:
    derived: Dict[str, Any] = {}

    # Pipeline inventory (ADR-007): the only source for step lists, counts and file tables.
    inventory = {}
    for name in PIPELINES:
        steps = enabled_steps(name, profile["pipeline"].get(name, []))
        inventory[name] = [{**s.as_dict(), "file": s.output} for s in steps]
    derived["inventory"] = inventory
    derived["step_counts"] = {k: max(len(v) - 1, 0) for k, v in inventory.items()}

    # Compound series title overhead, computed rather than typed.
    derived["title_overhead"] = {
        s["id"]: len(s["title_prefix"]) + len(s["separator"]) for s in identity.get("series", [])
    }

    # Budget totals (B34): each step's cap is the sum of its sub-step maxima.
    totals: Dict[str, Any] = {}
    for step, substeps in (profile.get("budgets", {}).get("discovery") or {}).items():
        totals[step] = {}
        for kind, parts in substeps.items():
            if isinstance(parts, dict):
                totals[step][kind] = sum(v[-1] if isinstance(v, list) else v for v in parts.values())
            else:
                totals[step][kind] = parts
    derived["budgets"] = {"discovery": totals}

    # Decisions in effect (ADR-029): walked from the schema, values from the profile.
    decisions = []
    for dp in decision_points():
        if not _decision_applies(dp["key"], profile, host):
            continue
        value = _get_path(profile, dp["key"])
        if value is _MISSING:
            errors.append(f"profile '{profile['id']}': decision point {dp['id']} requires key '{dp['key']}' ({dp['summary']})")
            continue
        meaning = (dp.get("choices") or {}).get(value) if isinstance(value, str) else None
        decisions.append({**dp, "value": value, "meaning": meaning})
    derived["decisions"] = decisions

    # Every decision point with its current value, whether or not it applies to this
    # profile: the setup prompt walks a new operator through all of them.
    catalog = []
    for dp in decision_points():
        value = _get_path(profile, dp["key"])
        choices = dp.get("choices") or {}
        catalog.append({
            "choices": {}, "tradeoff": "", **dp,
            "value": None if value is _MISSING else value,
            "meaning": choices.get(value) if isinstance(value, str) else None,
            "set": value is not _MISSING,
            "applies": _decision_applies(dp["key"], profile, host),
        })
    derived["decision_catalog"] = catalog

    return derived


def load_context(profile_id: str, host_override: Optional[str] = None, identity_override: Optional[Path] = None) -> Context:
    errors: List[str] = []
    profiles = discover("profile")
    if not profiles:
        raise ConfigError(["no profiles found in profiles/ (only _template.yaml is skipped)"])
    if profile_id not in profiles:
        raise ConfigError([f"unknown profile '{profile_id}'. Available: {', '.join(profiles)}"])

    errors.extend(validate_file("profile", profiles[profile_id]))
    profile = load_yaml(profiles[profile_id])

    platform_files = discover("platform")
    for path in platform_files.values():
        errors.extend(validate_file("platform", path))
    platforms = {pid: load_yaml(p) for pid, p in platform_files.items()}

    def need_platform(pid: Optional[str], kind: str, where: str) -> Optional[dict]:
        if pid is None:
            return None
        if pid not in platforms:
            errors.append(f"profile '{profile_id}': {where} '{pid}' has no platforms/{pid}.yaml")
            return None
        if platforms[pid].get("kind") != kind:
            errors.append(f"profile '{profile_id}': {where} '{pid}' is kind '{platforms[pid].get('kind')}', expected '{kind}'")
        return platforms[pid]

    platform = need_platform(profile.get("platform"), "publishing", "platform")
    channels = [need_platform(c, "social", "distribution channel") for c in profile.get("distribution_channels", [])]
    archive_cfg = profile.get("archive", {}) or {}
    archive = need_platform(archive_cfg.get("platform"), "archive", "archive.platform")

    domains = discover("domain")
    domain = None
    if profile.get("domain") not in domains:
        errors.append(f"profile '{profile_id}': domain '{profile.get('domain')}' has no domains/*.yaml")
    else:
        errors.extend(validate_file("domain", domains[profile["domain"]]))
        domain = load_yaml(domains[profile["domain"]])

    hosts = discover("host")
    host_id = host_override or profile.get("host")
    host = None
    if host_id not in hosts:
        errors.append(f"host '{host_id}' has no hosts/*.yaml. Available: {', '.join(hosts) or 'none'}")
    else:
        errors.extend(validate_file("host", hosts[host_id]))
        host = load_yaml(hosts[host_id])

    ident_path = identity_override or (ROOT / profile.get("identity_ref", "identity.local.yaml"))
    identity = None
    if not ident_path.exists():
        errors.append(f"identity file '{ident_path.name}' not found (profile identity_ref, or --identity)")
    else:
        identity = load_yaml(ident_path)
        errors.extend(f"{ident_path.name}: {e}" for e in validate(identity, load_schema("identity")))
        # The archive kind decides which identity.archive fields must be real; the rest are
        # blank, so templates that describe both kinds side by side still render.
        arch = identity.setdefault("archive", {})
        needed = {"connector_folder": ("folder_id", "folder_name"), "local_directory": ("path",)}
        for key in needed.get((profile.get("archive") or {}).get("kind"), ()):
            if not arch.get(key):
                errors.append(f"{ident_path.name}: archive.{key} is required for archive kind "
                              f"'{profile['archive']['kind']}'")
        for key in ("folder_id", "folder_name", "path", "owner_email", "coverage_note"):
            arch.setdefault(key, "")

    for name, ids in (profile.get("pipeline") or {}).items():
        if name in PIPELINES and isinstance(ids, list):
            errors.extend(handoff_errors(name, [str(i) for i in ids]))

    errors.extend(_resolve_refs(profile, profile_id))
    if identity is not None:
        series_ids = {s.get("id") for s in identity.get("series", [])}
        for i, t in enumerate(profile.get("article_types", [])):
            ref = t.get("series_ref")
            if ref and ref not in series_ids:
                errors.append(f"profile '{profile_id}': article_types[{i}].series_ref '{ref}' has no identity series with that id")
        pub_ids = {p.get("id") for p in identity.get("publications", [])}
        for pub in (profile.get("tags", {}).get("routing") or {}):
            if pub not in pub_ids:
                errors.append(f"profile '{profile_id}': tags.routing.{pub} names no identity publication")

    if errors or None in (platform, domain, host, identity) or any(c is None for c in channels):
        raise ConfigError(errors or ["configuration incomplete"])

    derived = _derive(profile, identity, host, errors)
    if errors:
        raise ConfigError(errors)

    used_platforms = {p["id"]: p for p in [platform, *channels, archive] if p}
    data = {
        "profile": profile,
        "platform": platform,
        "channels": channels,
        "archive": archive,
        "platforms_by_id": used_platforms,
        "domain": domain,
        "host": host,
        "identity": identity,
        "derived": derived,
    }
    ctx = Context(data=data)
    ctx.sources = {"profile": profile, "domain": domain, "identity": identity, "host": host}
    return ctx


def _resolve_refs(profile: dict, profile_id: str) -> List[str]:
    """Every *_ref value that names a dotted path must resolve inside the profile."""
    errors: List[str] = []

    def walk(node: Any, path: str) -> None:
        if isinstance(node, dict):
            for k, v in node.items():
                here = f"{path}.{k}" if path else k
                if k.endswith("_ref") and isinstance(v, str) and k not in ("identity_ref", "series_ref") and not v.startswith(("identity.", "platforms.", "state/")):
                    if _get_path(profile, v) is _MISSING:
                        errors.append(f"profile '{profile_id}': {here} -> '{v}' does not resolve")
                walk(v, here)
        elif isinstance(node, list):
            for i, v in enumerate(node):
                walk(v, f"{path}[{i}]")

    walk(profile, "")
    return errors
