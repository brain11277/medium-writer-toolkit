"""Package one render as an agent skill: a single folder with SKILL.md at its root, zipped.

The skill is the coding-agent render of the example profile, unchanged, plus skill/SKILL.md
and LICENSE.md. The render's own layout is kept as is (production/, tools/, ...) because the
steps cross-reference those paths; SKILL.md tells the agent how to set up a working folder
from them, the same way RUNBOOK.md tells a person.
"""

from __future__ import annotations

import json
import shutil
import stat
import zipfile
from pathlib import Path
from typing import Dict, List

from . import ROOT
from .config import load_context
from .render import DIST, _safe_clean, render_profile

SKILL_NAME = "medium-writer-toolkit"
SKILL_PROFILE = "example-medium"
SKILL_HOST = "coding-agent"
SKILL_SOURCE = ROOT / "skill" / "SKILL.md"
SKILL_EXTRA_FILES = ("LICENSE.md",)
SKILL_DROP = (".lintmeta.json",)
SKILL_EXECUTABLES = ("tools/corpus_tools.py",)
SKILL_OUT = DIST / "skill"

# LICENSE.md points readers to COMMERCIAL-LICENSE.md, which sits beside it in the repository
# but is not shipped in the skill. The packaged copy says to contact the licensor instead.
LICENSE_POINTER = (
    "For information about alternative licensing arrangements for the Licensed Work, see\n"
    "COMMERCIAL-LICENSE.md."
)
LICENSE_POINTER_SKILL = (
    "For information about alternative licensing arrangements for the Licensed Work, contact\n"
    "the Licensor."
)

# A fixed timestamp so the same inputs always give the same zip bytes.
_ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def build_skill(out_root: Path = SKILL_OUT) -> Dict[str, object]:
    """Render, assemble out_root/<name>/ and out_root/<name>.zip. Returns paths and errors."""
    ctx = load_context(SKILL_PROFILE, host_override=SKILL_HOST)
    result = render_profile(ctx, DIST / "_skill_render")
    if result["errors"]:
        return {"errors": list(result["errors"])}

    # The render's lint exemptions, kept so the package can be checked against the same rules.
    lintmeta = json.loads((result["dir"] / ".lintmeta.json").read_text())

    folder = out_root / SKILL_NAME
    _safe_clean(folder, extra_root=out_root)
    shutil.copytree(result["dir"], folder)
    for name in SKILL_DROP:
        for path in folder.rglob(name):
            path.unlink()
    shutil.copyfile(SKILL_SOURCE, folder / "SKILL.md")
    for name in SKILL_EXTRA_FILES:
        shutil.copyfile(ROOT / name, folder / name)
    license_path = folder / "LICENSE.md"
    license_text = license_path.read_text()
    if LICENSE_POINTER not in license_text:
        return {"errors": ["LICENSE.md no longer carries the COMMERCIAL-LICENSE.md pointer "
                           "the skill build rewrites; update LICENSE_POINTER in kit/skill.py"]}
    license_path.write_text(license_text.replace(LICENSE_POINTER, LICENSE_POINTER_SKILL))
    for rel in SKILL_EXECUTABLES:
        path = folder / rel
        path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)

    archive = out_root / f"{SKILL_NAME}.zip"
    files = sorted(p for p in folder.rglob("*") if p.is_file())
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in files:
            info = zipfile.ZipInfo(f"{SKILL_NAME}/{path.relative_to(folder).as_posix()}", _ZIP_DATE)
            mode = 0o755 if path.stat().st_mode & stat.S_IXUSR else 0o644
            info.external_attr = (stat.S_IFREG | mode) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            zf.writestr(info, path.read_bytes())
    return {"errors": [], "dir": folder, "zip": archive, "lintmeta": lintmeta,
            "files": [str(p.relative_to(folder)) for p in files]}


def frontmatter(text: str) -> Dict[str, str]:
    """The top-level keys of a SKILL.md frontmatter block (enough to check name/description)."""
    import yaml

    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}
    data = yaml.safe_load(text[4:end])
    return data if isinstance(data, dict) else {}


def check_package(archive: Path) -> List[str]:
    """Problems a marketplace upload check would reject. Empty means it looks fine."""
    problems: List[str] = []
    with zipfile.ZipFile(archive) as zf:
        names = zf.namelist()
        tops = {n.split("/", 1)[0] for n in names}
        if tops != {SKILL_NAME}:
            problems.append(f"expected one top-level folder '{SKILL_NAME}', found {sorted(tops)}")
        if f"{SKILL_NAME}/SKILL.md" not in names:
            problems.append("SKILL.md is not at the root of the skill folder")
        else:
            meta = frontmatter(zf.read(f"{SKILL_NAME}/SKILL.md").decode())
            if meta.get("name") != SKILL_NAME:
                problems.append(f"frontmatter name is {meta.get('name')!r}, must match the folder")
            if not str(meta.get("description", "")).strip():
                problems.append("frontmatter description is missing")
        for local in ("identity.local.yaml", "denylist.local.txt"):
            if any(n.endswith("/" + local) for n in names):
                problems.append(f"{local} is in the package")
        for n in names:
            info = zf.getinfo(n)
            if stat.S_ISLNK(info.external_attr >> 16):
                problems.append(f"{n} is a symlink")
        for rel in SKILL_EXECUTABLES:
            info = zf.getinfo(f"{SKILL_NAME}/{rel}")
            if not (info.external_attr >> 16) & stat.S_IXUSR:
                problems.append(f"{rel} is not executable")
    return problems
