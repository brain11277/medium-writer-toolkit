#!/usr/bin/env python3
"""medium-writer-toolkit build entrypoint.

    python build.py --profile example-medium        # same as: build --profile ...
    python build.py build --profile <id> [--host <id>] [--out dist/] [--identity <file>]
    python build.py build --all [--update-golden]
    python build.py lint [--profile <id>] [--host <id>] [--strict]
    python build.py validate
    python build.py list
    python build.py preview --template production/02-edit.md.j2 [--profile <id>] [--host <id>]
    python build.py skill [--out <dir>]              # agent-skill zip under dist/skill/
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from kit import ROOT
from kit.config import ConfigError, discover, load_context, validate_all
from kit.render import DIST, _safe_clean, render_profile

GOLDEN = ROOT / "tests" / "golden"
GOLDEN_HOSTS = ("generic-chat", "desktop-agent-with-connectors")

# Committed renders: usable without running Python. One per host someone is likely to have.
RENDERED = ROOT / "rendered"
RENDERED_PROFILE = "example-medium"
RENDERED_HOSTS = ("generic-chat", "assistant-with-files", "coding-agent")
CHECK_ROOT = ROOT / "dist" / "_rendered_check"


def _fail(messages) -> int:
    for m in messages:
        print(f"  - {m}", file=sys.stderr)
    return 2


def cmd_build(args) -> int:
    profiles = list(discover("profile"))
    if not profiles:
        print("build: no profiles found in profiles/. Copy profiles/_template.yaml to start one.", file=sys.stderr)
        return 2
    if args.all:
        targets = [(p, h) for p in profiles for h in discover("host")]
    elif args.profile:
        targets = [(args.profile, args.host)]
    else:
        print("build: pass --profile <id> or --all", file=sys.stderr)
        return 2

    out_root = Path(args.out).resolve() if args.out else DIST
    status = 0
    for pid, hid in targets:
        try:
            ctx = load_context(pid, host_override=hid, identity_override=Path(args.identity).resolve() if args.identity else None)
        except ConfigError as exc:
            print(f"build {pid}/{hid or '(profile host)'}: configuration errors", file=sys.stderr)
            status = _fail(exc.messages)
            continue
        result = render_profile(ctx, out_root)
        label = f"{pid}/{ctx.data['host']['id']}"
        if result["errors"]:
            print(f"build {label}: failed", file=sys.stderr)
            status = _fail(result["errors"])
            continue
        print(f"build {label}: {len(result['written'])} files -> {_rel(result['dir'])}")
        for s in result["skipped"]:
            print(f"  (skipped, not written yet) {s}")
        if args.update_golden and ctx.data["host"]["id"] in GOLDEN_HOSTS:
            dest = GOLDEN / pid / ctx.data["host"]["id"]
            _safe_clean(dest)
            shutil.copytree(result["dir"], dest)
            print(f"  golden updated: {_rel(dest)}")
    return status


def cmd_preview(args) -> int:
    """Render one template for one profile and host and print it (template authoring aid)."""
    from kit.render import make_env

    try:
        ctx = load_context(args.profile, host_override=args.host)
    except ConfigError as exc:
        print("preview: configuration errors", file=sys.stderr)
        return _fail(exc.messages)
    env = make_env()
    try:
        text = env.get_template(args.template).render(**ctx.tracked())
    except Exception as exc:  # show the Jinja error plainly; this is an authoring tool
        print(f"preview: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    if args.out:
        Path(args.out).write_text(text)
        print(f"preview: {len(text.splitlines())} lines -> {args.out}")
    else:
        sys.stdout.write(text)
    return 0


def cmd_docs(args) -> int:
    from kit.docs import GENERATED, write_docs

    if args.check:
        stale = write_docs(check=True)
        for s in stale:
            print(f"docs: docs/{s} is stale; run `python build.py docs`", file=sys.stderr)
        return 1 if stale else 0
    write_docs()
    print("docs: wrote " + ", ".join(f"docs/{n}" for n in GENERATED))
    return 0


def cmd_rendered(args) -> int:
    """Write (or verify) the committed renders under rendered/.

    These exist so someone can use the toolkit without running Python at all: clone, open
    rendered/<host>/RUNBOOK.md, paste. They are a release artifact, rebuilt on a version
    bump rather than on every commit, and `--check` compares content so a stale render
    cannot pass by having a newer timestamp.
    """
    from kit.render import make_env  # noqa: F401  (import cost only when this runs)

    profile = args.profile or RENDERED_PROFILE
    stale, missing = [], []
    for hid in RENDERED_HOSTS:
        try:
            ctx = load_context(profile, host_override=hid)
        except ConfigError as exc:
            print(f"rendered {profile}/{hid}: configuration errors", file=sys.stderr)
            return _fail(exc.messages)
        dest = RENDERED / hid
        if args.check:
            fresh = render_profile(ctx, CHECK_ROOT)
            if fresh["errors"]:
                return _fail(fresh["errors"])
            fresh_dir = fresh["dir"]
            for path in sorted(p for p in fresh_dir.rglob("*") if p.is_file()):
                rel = path.relative_to(fresh_dir)
                have = dest / rel
                if not have.exists():
                    missing.append(f"{hid}/{rel}")
                elif have.read_bytes() != path.read_bytes():
                    stale.append(f"{hid}/{rel}")
            if dest.exists():
                fresh_names = {p.relative_to(fresh_dir) for p in fresh_dir.rglob("*") if p.is_file()}
                for path in sorted(p for p in dest.rglob("*") if p.is_file()):
                    if path.relative_to(dest) not in fresh_names:
                        stale.append(f"{hid}/{path.relative_to(dest)} (no longer rendered)")
            continue
        result = render_profile(ctx, CHECK_ROOT)
        if result["errors"]:
            return _fail(result["errors"])
        _safe_clean(dest, extra_root=RENDERED)
        shutil.copytree(result["dir"], dest)
        print(f"rendered: {profile}/{hid} -> {_rel(dest)}")

    if args.check:
        for name in missing:
            print(f"rendered: {name} is missing; run `make rendered`", file=sys.stderr)
        for name in stale:
            print(f"rendered: {name} is stale; run `make rendered`", file=sys.stderr)
        if missing or stale:
            return 1
        print(f"rendered: up to date ({len(RENDERED_HOSTS)} hosts)")
    return 0


def cmd_skill(args) -> int:
    """Package the coding-agent render as an agent skill zip under dist/skill/."""
    from kit.skill import SKILL_OUT, build_skill, check_package

    try:
        result = build_skill(Path(args.out).resolve() if args.out else SKILL_OUT)
    except ConfigError as exc:
        print("skill: configuration errors", file=sys.stderr)
        return _fail(exc.messages)
    if result["errors"]:
        print("skill: render failed", file=sys.stderr)
        return _fail(result["errors"])
    problems = check_package(result["zip"])
    if problems:
        print("skill: package check failed", file=sys.stderr)
        return _fail(problems)
    print(f"skill: {len(result['files'])} files -> {_rel(result['zip'])}")
    return 0


def cmd_lint(args) -> int:
    from kit.lint import run_lint

    if not discover("profile"):
        print("lint: no profiles found in profiles/", file=sys.stderr)
        return 2
    findings = run_lint([args.profile] if args.profile else None, [args.host] if args.host else None)
    errors = [f for f in findings if f.severity == "error"]
    warns = [f for f in findings if f.severity == "warn"]
    for f in errors + (warns if args.verbose else []):
        print(f)
    if warns and not args.verbose:
        by_check = {}
        for w in warns:
            by_check[w.check] = by_check.get(w.check, 0) + 1
        print("warnings: " + ", ".join(f"{k} {v}" for k, v in sorted(by_check.items())) + " (use --verbose to list)")
    print(f"lint: {len(errors)} errors, {len(warns)} warnings")
    if errors or (args.strict and warns):
        return 1
    return 0


def cmd_validate(args) -> int:
    counts = {axis: len(discover(axis)) for axis in ("profile", "platform", "domain", "host")}
    errors = validate_all()
    if not any(counts.values()):
        print("validate: no config files found (profiles/, platforms/, domains/, hosts/ are empty)", file=sys.stderr)
        return 2
    if errors:
        print("validate: schema errors", file=sys.stderr)
        return _fail(errors)
    print("validate: ok (" + ", ".join(f"{v} {k}s" for k, v in counts.items()) + ")")
    return 0


def cmd_list(args) -> int:
    for axis in ("profile", "platform", "domain", "host"):
        ids = list(discover(axis))
        print(f"{axis}s: {', '.join(ids) if ids else '(none)'}")
    return 0


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0].startswith("-") and argv[0] not in ("-h", "--help"):
        argv.insert(0, "build")

    parser = argparse.ArgumentParser(prog="build.py", description="Render Medium article pipelines from config.")
    sub = parser.add_subparsers(dest="command", required=True)

    b = sub.add_parser("build", help="validate and render")
    b.add_argument("--profile")
    b.add_argument("--host")
    b.add_argument("--all", action="store_true")
    b.add_argument("--out")
    b.add_argument("--identity")
    b.add_argument("--update-golden", action="store_true")
    b.set_defaults(func=cmd_build)

    l = sub.add_parser("lint", help="render and run every lint check")
    l.add_argument("--profile")
    l.add_argument("--host")
    l.add_argument("--strict", action="store_true", help="warnings fail too")
    l.add_argument("--verbose", action="store_true")
    l.set_defaults(func=cmd_lint)

    pv = sub.add_parser("preview", help="render one template and print it")
    pv.add_argument("--template", required=True, help="path under templates/, e.g. production/02-edit.md.j2")
    pv.add_argument("--profile", default="example-medium")
    pv.add_argument("--host")
    pv.add_argument("--out")
    pv.set_defaults(func=cmd_preview)

    dc = sub.add_parser("docs", help="regenerate docs built from config (citations, decision points)")
    dc.add_argument("--check", action="store_true", help="fail if a generated doc is stale")
    dc.set_defaults(func=cmd_docs)

    v = sub.add_parser("validate", help="schema-check every config file")
    v.set_defaults(func=cmd_validate)

    ls = sub.add_parser("list", help="list profiles, platforms, domains, hosts")
    ls.set_defaults(func=cmd_list)

    rd = sub.add_parser("rendered", help="write the committed renders under rendered/")
    rd.add_argument("--profile")
    rd.add_argument("--check", action="store_true", help="fail if a committed render is stale")
    rd.set_defaults(func=cmd_rendered)

    sk = sub.add_parser("skill", help="package the coding-agent render as an agent skill zip")
    sk.add_argument("--out", help="output folder (default dist/skill/)")
    sk.set_defaults(func=cmd_skill)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
