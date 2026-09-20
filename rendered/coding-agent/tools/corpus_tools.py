#!/usr/bin/env python3
"""corpus_tools.py: lint, build and check the corpus surfaces, and report the committed set.

corpus-full.md is the only hand-authored corpus file. corpus.md and spent-evidence.md are
GENERATED from it and are never hand-edited. Everything specific to one operator (state and
output paths, published-index section names, publication and article type tokens, the
COMMITMENT block field names, topic-queue statuses) comes from corpus_tools.config.json next
to this script, written by the kit build. Override it with --config <path>.

  python3 tools/corpus_tools.py lint
  python3 tools/corpus_tools.py check
  python3 tools/corpus_tools.py build [--write]
  python3 tools/corpus_tools.py committed
  python3 tools/corpus_tools.py queue

lint       Validates every corpus-full.md record (header shape, known type, all fields
           present, non-empty and in order, no duplicate IDs, a thesis that argues rather
           than describes coverage), cross-checks the published tables of
           published-index.md in both directions (missing IDs, date disagreements), warns
           on overdue rows in the Scheduled table, then runs `committed`. Exit 1 on any
           ERROR.
check      Regenerates corpus.md and spent-evidence.md in memory and diffs them against
           disk. Exit 1 if either is stale or was hand-edited.
build      Regenerates both files. Without --write it prints the diff and writes nothing.
           With --write it backs up the current files to the backups folder first.
committed  Walks every run folder under the output path and reports it as committed
           ground (slug, type, lifecycle, target slot, article ID) from the COMMITMENT block
           of its publish checklist. A folder with a draft but no parseable block reports
           UNKNOWN / UNASSIGNED and still counts as committed. Exit 1 on a defect: a
           DRAFTED or SCHEDULED folder with no Scheduled row, a PUBLISHED folder with no
           article ID or an ID missing from the published tables, or one slot claimed by
           two folders.
queue      Reads topic-queue.md and prints the status tally, the next number to assign,
           and every OPEN row's expiry under both clocks: age (days since Checked) and
           commitment (anything in the committed set later than Checked). Exit 1 if a row
           carries an unknown status.

Standard library only.
"""
import collections
import datetime
import difflib
import json
import pathlib
import re
import shutil
import sys

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_CONFIG = HERE / "corpus_tools.config.json"

# Placeholders the tool itself writes for a folder it cannot parse.
UNKNOWN = "UNKNOWN"

NONARG = re.compile(r"^(explores|discusses|covers|looks at|examines|introduces|"
                    r"a look at|an overview|talks about)\b", re.I)

# Markers that separate a generated file's hand-written preamble from its generated body.
MARK_SCAN = "| ID | Date | Type | Thesis |"
MARK_SPENT = "## Hard exclusion: spent two or more times"


# ----------------------------------------------------------------------
# configuration
# ----------------------------------------------------------------------

def _config_path(argv):
    for i, a in enumerate(argv):
        if a == "--config" and i + 1 < len(argv):
            return pathlib.Path(argv[i + 1]).expanduser().resolve()
        if a.startswith("--config="):
            return pathlib.Path(a.split("=", 1)[1]).expanduser().resolve()
    return DEFAULT_CONFIG


def _strip_config_args(argv):
    out, skip = [], False
    for i, a in enumerate(argv):
        if skip:
            skip = False
            continue
        if a == "--config":
            skip = True
            continue
        if a.startswith("--config="):
            continue
        out.append(a)
    return out


def load_config(path):
    if not path.exists():
        print("corpus_tools: config not found: %s (pass --config <path>)" % path)
        sys.exit(2)
    cfg = json.loads(path.read_text(encoding="utf-8"))
    base = path.parent
    root = (base / cfg.get("root", "..")).resolve()
    paths = cfg.get("paths", {})
    files = cfg.get("files", {})
    state = root / paths.get("state", "state/")
    c = {
        "cfg": cfg,
        "ROOT": root,
        "STATE": state,
        "STATE_REL": paths.get("state", "state/"),
        "OUTPUT": root / paths.get("output", "output/"),
        "DISCOVERY": (root / paths["discovery_output"]).resolve() if paths.get("discovery_output") else None,
        "BACKUPS": root / paths.get("backups", paths.get("state", "state/") + "archive/"),
        "FULL": state / files.get("corpus_full", "corpus-full.md"),
        "SCAN": state / files.get("corpus", "corpus.md"),
        "SPENT": state / files.get("spent_evidence", "spent-evidence.md"),
        "INDEX": state / files.get("published_index", "published-index.md"),
        "QUEUE": state / files.get("topic_queue", "topic-queue.md"),
        "ALIASES": state / files.get("aliases", "corpus-aliases.tsv"),
        "STOPLIST": (base / cfg["stoplist"]) if cfg.get("stoplist") else None,
    }
    corpus = cfg.get("corpus", {})
    c["FIELDS"] = corpus.get("fields", ["Title", "Thesis", "Positions", "Retracts", "Links", "Spent"])
    c["THESIS_MAX"] = int(corpus.get("thesis_max_words", 25))
    c["TYPES"] = set(cfg.get("article_types", []))
    c["PUBS"] = set(cfg.get("publications", []))
    c["EXTERNAL_PREFIX"] = cfg.get("external_form_prefix") or None
    aid = cfg.get("article_id", {})
    c["ID_PATTERN"] = aid.get("pattern") or None
    c["ID_URL"] = aid.get("url") or None
    idx = cfg.get("published_index", {})
    c["PUBLISHED_SECTIONS"] = idx.get("published_sections", [])
    c["SCHEDULED"] = idx.get("scheduled_section", "Scheduled, not yet published")
    c["DATE_COL"] = idx.get("date_column", "Date")
    c["ID_COL"] = idx.get("id_column", "Article ID")
    com = cfg.get("commitment", {})
    c["CHECKLIST"] = com.get("file", "publish-checklist.md")
    c["DRAFT"] = com.get("draft_file", "draft.md")
    # A folder holding only a spine is a run waiting on its author: committed ground with
    # nothing written yet. Empty when the pipeline has no spine step.
    c["SPINE"] = com.get("spine_file", "") or None
    c["COMMIT_MARKER"] = com.get("marker", "COMMITMENT")
    c["COMMIT_FIELDS"] = com.get("fields", {"Slug": "slug", "Article Type": "type", "Publication": "pub",
                                            "Lifecycle": "lifecycle", "Target slot": "slot", "Article ID": "id"})
    c["COMMIT_MIN"] = int(com.get("min_fields", 4))
    c["COMMIT_LINES"] = int(com.get("scan_lines", 12))
    life = com.get("lifecycle", {})
    c["L_DRAFTED"] = life.get("drafted", "DRAFTED")
    c["L_SCHEDULED"] = life.get("scheduled", "SCHEDULED")
    c["L_PUBLISHED"] = life.get("published", "PUBLISHED")
    c["UNASSIGNED"] = com.get("unassigned", idx.get("unassigned", "UNASSIGNED"))
    c["NO_ID"] = com.get("no_id", "NONE")
    q = cfg.get("topic_queue", {})
    c["QUEUE_STATES"] = q.get("statuses", ["OPEN", "COMMITTED", "PUBLISHED", "RETIRED", "DROPPED"])
    c["QUEUE_OPEN"] = q.get("open", c["QUEUE_STATES"][0] if c["QUEUE_STATES"] else "OPEN")
    c["QUEUE_EXPIRY"] = int(q.get("expiry_days", 90))
    return c


C = {}


def _hdr():
    ident = C["ID_PATTERN"] or r"\S+"
    return re.compile(r"^### (%s) \| (\d{4}-\d{2}-\d{2}) \| (\S+) \| (\S+)$" % ident)


def _read(path):
    return path.read_text(encoding="utf-8") if path.exists() else ""


# ----------------------------------------------------------------------
# corpus-full.md and published-index.md
# ----------------------------------------------------------------------

def parse_full():
    """corpus-full.md -> [ {id,date,type,pub,line,<fields>...} ], plus errors."""
    records, errors, cur = [], [], None
    hdr = _hdr()
    fields = C["FIELDS"]
    for n, line in enumerate(_read(C["FULL"]).splitlines(), 1):
        m = hdr.match(line)
        if m:
            if cur:
                records.append(cur)
            cur = {"id": m.group(1), "date": m.group(2), "type": m.group(3),
                   "pub": m.group(4), "line": n, "order": []}
            continue
        if line.startswith("### "):
            errors.append((n, "malformed record header: %s" % line[:80]))
            continue
        fm = re.match(r"^\*\*(\w+):\*\*\s?(.*)$", line)
        if fm and cur is not None and fm.group(1) in fields:
            cur[fm.group(1)] = fm.group(2).strip()
            cur["order"].append(fm.group(1))
    if cur:
        records.append(cur)
    return records, errors


def sections(text):
    """'## ' heading text -> section body, in file order."""
    out, name, body = [], None, []
    for line in text.splitlines():
        if line.startswith("## "):
            if name is not None:
                out.append((name, "\n".join(body)))
            name, body = line[3:].strip(), []
        elif name is not None:
            body.append(line)
    if name is not None:
        out.append((name, "\n".join(body)))
    return out


def section_body(text, heading):
    for name, body in sections(text):
        if name.startswith(heading):
            return body
    return None


def _extract_id(cell):
    if C["ID_PATTERN"]:
        m = re.search(C["ID_PATTERN"], cell)
        return m.group(0) if m else None
    cell = re.sub(r"[`\[\]]", "", cell).split("(")[0].strip()
    return cell or None


def _table_rows(body):
    """Markdown table rows in a section body -> [ {header: cell} ]."""
    rows, header = [], None
    for line in body.splitlines():
        s = line.strip()
        if not s.startswith("|"):
            header = None
            continue
        cells = [x.strip() for x in s.strip("|").split("|")]
        if header is None:
            header = cells
            continue
        if set(s) <= set("|-: "):
            continue
        rows.append(dict(zip(header, cells)))
    return rows


def index_rows():
    """published-index.md -> {id: date} for the published tables only."""
    text = _read(C["INDEX"])
    wanted = C["PUBLISHED_SECTIONS"]
    out = {}
    for name, body in sections(text):
        if name.startswith(C["SCHEDULED"]):
            continue
        if wanted and not any(name.startswith(w) for w in wanted):
            continue
        for row in _table_rows(body):
            d = row.get(C["DATE_COL"], "")
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
                continue
            i = _extract_id(row.get(C["ID_COL"], ""))
            if i:
                out[i] = d
    return out


def scheduled_body():
    """The Scheduled table's rows only, so prose in that section never matches a slot."""
    body = section_body(_read(C["INDEX"]), C["SCHEDULED"]) or ""
    return "\n".join(l for l in body.splitlines() if l.strip().startswith("|"))


def scheduled_overdue():
    """Rows in the Scheduled table whose date has passed: the promote step is behind."""
    body = section_body(_read(C["INDEX"]), C["SCHEDULED"])
    if body is None:
        return []
    today = datetime.date.today().isoformat()
    out = []
    for line in body.splitlines():
        m = re.match(r"\| (\d{4}-\d{2}-\d{2}) \| ([^|]+)\|", line)
        if m and m.group(1) < today:
            out.append((m.group(1), m.group(2).strip()))
    return out


def _pub_known(pub):
    if not C["PUBS"] or pub in C["PUBS"]:
        return True
    return bool(C["EXTERNAL_PREFIX"] and pub.startswith(C["EXTERNAL_PREFIX"]))


def lint():
    records, errors = parse_full()
    warns = []
    seen = {}
    fields = C["FIELDS"]
    for r in records:
        tag = "%s (line %d)" % (r["id"], r["line"])
        if r["id"] in seen:
            errors.append((r["line"], "duplicate id, first seen line %d" % seen[r["id"]]))
        seen[r["id"]] = r["line"]
        if r["type"] not in C["TYPES"]:
            errors.append((r["line"], "%s: type %r not in %s" % (tag, r["type"], sorted(C["TYPES"]))))
        if not _pub_known(r["pub"]):
            warns.append((r["line"], "%s: publication %r not in %s" % (tag, r["pub"], sorted(C["PUBS"]))))
        missing = [f for f in fields if f not in r]
        if missing:
            errors.append((r["line"], "%s: missing field(s) %s" % (tag, ", ".join(missing))))
        if r.get("order") and r["order"] != [f for f in fields if f in r]:
            errors.append((r["line"], "%s: fields out of schema order: %s" % (tag, r["order"])))
        for f in fields:
            if f in r and not r[f]:
                errors.append((r["line"], "%s: field %s is empty" % (tag, f)))
        th = r.get("Thesis", "")
        if th.startswith("UNREADABLE"):
            warns.append((r["line"], "%s: thesis is UNREADABLE, article was never extracted" % tag))
        elif th:
            wc = len(th.split())
            if wc > C["THESIS_MAX"]:
                warns.append((r["line"], "%s: thesis is %d words, schema caps at %d" % (tag, wc, C["THESIS_MAX"])))
            if NONARG.match(th):
                errors.append((r["line"], "%s: thesis states coverage, not an argument: %r" % (tag, th[:60])))
            if not th.endswith((".", '."', ".'")):
                warns.append((r["line"], "%s: thesis does not end in a period" % tag))

    idx = index_rows()
    fids = {r["id"] for r in records}
    for i in sorted(idx.keys() - fids):
        errors.append((0, "in published-index but missing from corpus-full: %s" % i))
    for i in sorted(fids - idx.keys()):
        errors.append((0, "in corpus-full but missing from published-index: %s" % i))
    for r in records:
        if r["id"] in idx and idx[r["id"]] != r["date"]:
            errors.append((r["line"], "%s: date %s disagrees with published-index %s"
                           % (r["id"], r["date"], idx[r["id"]])))

    for d, t in scheduled_overdue():
        warns.append((0, "OVERDUE SCHEDULED ROW %s %s: promote step is behind, "
                         "both coverage surfaces are blind to this article" % (d, t[:60])))

    print("records: %d | published-index: %d" % (len(records), len(idx)))
    for n, msg in sorted(warns):
        print("  WARN  %s" % msg)
    for n, msg in sorted(errors):
        print("  ERROR %s" % msg)
    print("%d error(s), %d warning(s)" % (len(errors), len(warns)))
    return 1 if errors else 0


# ----------------------------------------------------------------------
# generation
# ----------------------------------------------------------------------

def preamble(path, marker):
    """Everything in an existing generated file above its GENERATED marker."""
    if not path.exists():
        return ""
    txt = path.read_text(encoding="utf-8")
    return txt.split(marker)[0] if marker in txt else ""


def load_stoplist():
    pats = []
    f = C["STOPLIST"]
    if f and f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                pats.append(re.compile(line, re.I))
    return pats


def load_aliases():
    """corpus-aliases.tsv: <canonical label>\\t<regex>[\\t<note>].

    Hand-curated recall patterns. The optional third column is a standing note appended
    to that item's line, which is how a retracted source says something stronger than
    "do not re-spend".
    """
    out = []
    f = C["ALIASES"]
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) >= 2:
                note = parts[2].strip() if len(parts) > 2 else ""
                out.append((parts[0].strip(), re.compile(parts[1].strip(), re.I), note))
    return out


def _id_cell(aid):
    if C["ID_URL"]:
        return "[`%s`](%s)" % (aid, C["ID_URL"].replace("{article_id}", aid))
    return "`%s`" % aid


def build_scan(records):
    rows = sorted(records, key=lambda r: (r["date"], r["id"]), reverse=True)
    body = [MARK_SCAN, "|---|---|---|---|"]
    for r in rows:
        body.append("| %s | %s | %s | %s |" % (_id_cell(r["id"]), r["date"], r["type"], r.get("Thesis", "")))
    return "\n".join(body) + "\n"


def spent_items(r, stop):
    """Spent field -> normalized item list, stoplist applied."""
    raw = r.get("Spent", "")
    if not raw or raw.strip().lower().startswith("none"):
        return []
    out = []
    for item in raw.split(";"):
        item = item.strip().rstrip(".")
        if not item or item.lower() == "none":
            continue
        if any(p.search(item) for p in stop):
            continue
        out.append(item)
    return out


def build_spent(records):
    stop, aliases = load_stoplist(), load_aliases()
    notes = {lbl: note for lbl, _, note in aliases}
    by_alias = collections.OrderedDict((lbl, []) for lbl, _, _ in aliases)
    singles = collections.defaultdict(set)
    for r in records:
        full_spent = r.get("Spent", "")
        for lbl, pat, _ in aliases:
            if pat.search(full_spent):
                by_alias[lbl].append(r["id"])
        for item in spent_items(r, stop):
            if not any(pat.search(item) for _, pat, _ in aliases):
                singles[item].add(r["id"])

    hard = [(lbl, sorted(set(ids))) for lbl, ids in by_alias.items() if len(set(ids)) >= 2]
    once = [(lbl, sorted(set(ids))) for lbl, ids in by_alias.items() if len(set(ids)) == 1]
    once += [(item, sorted(ids)) for item, ids in singles.items()]
    once.sort(key=lambda x: x[0].lower())

    grep_path = C["STATE_REL"] + C["SPENT"].name
    L = []
    L.append("%s (%d items)\n" % (MARK_SPENT, len(hard)))
    L.append("A third use reads as a tic. Do not re-spend these without an explicit override.\n")
    for lbl, ids in sorted(hard, key=lambda x: (-len(x[1]), x[0].lower())):
        line = "- **%s**: %dx (%s)" % (lbl, len(ids), ", ".join(ids))
        if notes.get(lbl):
            line += "  **%s**" % notes[lbl]
        L.append(line)
    L.append("")
    L.append("## Spent once (%d items)\n" % len(once))
    L.append("**Do not read this section. Grep it** for a specific proposed source before using it:\n")
    L.append("```\ngrep -i '<proposed source>' %s\n```\n" % grep_path)
    L.append("Available with a stated reason; a second use is the last one.\n")
    for lbl, ids in once:
        L.append("- %s  (%s)" % (lbl, ", ".join(ids)))
    return "\n".join(L) + "\n"


def generate():
    records, errors = parse_full()
    if errors:
        print("refusing to generate: %s has %d parse error(s). Run lint." % (C["FULL"].name, len(errors)))
        sys.exit(1)
    return (preamble(C["SCAN"], MARK_SCAN) + build_scan(records),
            preamble(C["SPENT"], MARK_SPENT) + build_spent(records))


def diff(label, new, path):
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    if old == new:
        print("  OK    %s is in sync with %s" % (label, C["FULL"].name))
        return 0
    d = list(difflib.unified_diff(old.splitlines(), new.splitlines(),
                                  "on disk", "generated", lineterm="", n=0))
    adds = len([l for l in d if l.startswith("+") and not l.startswith("+++")])
    dels = len([l for l in d if l.startswith("-") and not l.startswith("---")])
    print("  STALE %s: %d line(s) would be added, %d removed" % (label, adds, dels))
    for l in d[:40]:
        print("        %s" % l[:150])
    if len(d) > 40:
        print("        ... %d more diff lines" % (len(d) - 40))
    return 1


# ----------------------------------------------------------------------
# committed set
# ----------------------------------------------------------------------

def _unset(v):
    return v in (C["UNASSIGNED"], "", UNKNOWN)


def commitment_blocks():
    """<output>/*/ -> one record per run folder. Never raises on a malformed folder."""
    rows = []
    out = C["OUTPUT"]
    if not out.is_dir():
        return rows
    fields = C["COMMIT_FIELDS"]
    field_re = re.compile(r"^\s*(%s):\s+(\S.*?)\s*$" % "|".join(re.escape(k) for k in fields))
    for folder in sorted(p for p in out.iterdir() if p.is_dir()):
        if C["DISCOVERY"] is not None and folder.resolve() == C["DISCOVERY"]:
            continue
        rec = {"folder": folder.name, "slug": folder.name, "type": UNKNOWN,
               "pub": UNKNOWN, "lifecycle": UNKNOWN, "slot": C["UNASSIGNED"],
               "id": C["NO_ID"], "has_draft": (folder / C["DRAFT"]).exists(),
               "has_spine": bool(C["SPINE"]) and (folder / C["SPINE"]).exists(), "parsed": False}
        chk = folder / C["CHECKLIST"]
        if chk.exists():
            txt = chk.read_text(encoding="utf-8", errors="ignore")
            if C["COMMIT_MARKER"] in txt:
                body = txt.split(C["COMMIT_MARKER"], 1)[1]
                seen = 0
                for line in body.splitlines()[:C["COMMIT_LINES"]]:
                    m = field_re.match(line)
                    if m:
                        rec[fields[m.group(1)]] = m.group(2).strip()
                        seen += 1
                rec["parsed"] = seen >= C["COMMIT_MIN"]
        rows.append(rec)
    return rows


def check_committed():
    """Report the committed set. Errors are defects; notes are folders without a block."""
    rows = commitment_blocks()
    idx = index_rows()
    sched = scheduled_body()
    errors, notes, slots = [], [], collections.defaultdict(list)

    print("  %-46s %-16s %-12s %-12s %s" % ("SLUG", "TYPE", "LIFECYCLE", "SLOT", "ID"))
    for r in rows:
        if not (r["has_draft"] or r["has_spine"]):
            continue
        life = r["lifecycle"] if r["has_draft"] else "AWAITING_DRAFT"
        print("  %-46s %-16s %-12s %-12s %s" % (r["slug"][:46], r["type"][:16],
              life[:12], r["slot"][:12], r["id"]))

        if not r["parsed"]:
            # A folder with no parseable COMMITMENT block is not a defect. Never guess
            # whether it published by matching slug words against the index: titles drift
            # from slugs, so the guess is unreliable in both directions. It is reported
            # UNKNOWN and counted as committed, which is the conservative answer.
            notes.append("%s: predates the COMMITMENT block; counted as committed, "
                         "lifecycle not determinable without reading the folder" % r["slug"])
            continue

        if r["lifecycle"] in (C["L_DRAFTED"], C["L_SCHEDULED"]):
            key = r["slot"] if not _unset(r["slot"]) else C["UNASSIGNED"]
            if key not in sched:
                errors.append("%s: lifecycle %s, slot %s, but no matching row in the "
                              "Scheduled table" % (r["slug"], r["lifecycle"], r["slot"]))
        if r["lifecycle"] == C["L_PUBLISHED"]:
            aid = r["id"].strip("`")
            if aid in (C["NO_ID"], "", UNKNOWN):
                errors.append("%s: lifecycle %s with no Article ID" % (r["slug"], C["L_PUBLISHED"]))
            elif aid not in idx:
                errors.append("%s: Article ID %s is not in the published tables"
                              % (r["slug"], aid))
        if not _unset(r["slot"]):
            slots[r["slot"]].append(r["slug"])

    for slot, who in sorted(slots.items()):
        if len(who) > 1:
            errors.append("slot %s claimed by %d folders: %s" % (slot, len(who), ", ".join(who)))

    drafted = [r for r in rows if r["has_draft"]]
    awaiting = [r for r in rows if r["has_spine"] and not r["has_draft"]]
    unparsed = [r for r in drafted if not r["parsed"]]
    print("\n  %d run folders with a draft, all counted as committed ground. "
          "%d carry a COMMITMENT block, %d predate it."
          % (len(drafted), len(drafted) - len(unparsed), len(unparsed)))
    if awaiting:
        print("  %d folder(s) hold a spine and no draft: committed ground, awaiting the author."
              % len(awaiting))
        for r in awaiting:
            print("    %s" % r["slug"])
    if notes:
        print("  %d folder(s) predate the COMMITMENT block. They are counted as committed;"
              % len(notes))
        print("  their lifecycle is not determinable from disk and is not guessed.")
    for e in errors:
        print("  ERROR %s" % e)
    return 1 if errors else 0


# ----------------------------------------------------------------------
# topic queue
# ----------------------------------------------------------------------

def queue_rows():
    """topic-queue.md -> list of dicts. Tolerates a malformed row rather than raising."""
    rows = []
    if not C["QUEUE"].exists():
        return rows
    for line in C["QUEUE"].read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*(\S+)\s*\|\s*(.+?)\s*\|\s*(\S+)\s*\|\s*(\S+)\s*\|\s*$", line)
        if m:
            rows.append({"n": int(m.group(1)), "added": m.group(2), "topic": m.group(3),
                         "status": m.group(4), "checked": m.group(5)})
    return rows


def check_queue():
    rows = queue_rows()
    if not rows:
        print("  %s: no parseable rows" % C["QUEUE"].name)
        return 1
    committed = [r for r in commitment_blocks() if r["has_draft"]]

    def folder_date(r):
        """A committed folder's effective date: its slot if set, else the folder date prefix."""
        if not _unset(r["slot"]):
            return r["slot"]
        m = re.match(r"(\d{4}-\d{2}-\d{2})", r["folder"])
        return m.group(1) if m else "0000-00-00"

    comm_dates = sorted((folder_date(r), r["folder"]) for r in committed)
    today = datetime.date.today()
    tally = collections.Counter(r["status"] for r in rows)
    states = C["QUEUE_STATES"]
    expiry = C["QUEUE_EXPIRY"]
    errors = []

    print("  %-4s %-11s %-11s %-38s %s" % ("#", "STATUS", "CHECKED", "TOPIC", "EXPIRY"))
    for r in rows:
        if r["status"] not in states:
            errors.append("#%d: unknown status %r" % (r["n"], r["status"]))
        note = ""
        if r["status"] == C["QUEUE_OPEN"]:
            try:
                chk = datetime.date.fromisoformat(r["checked"])
                age_days = (today - chk).days
                age_note = "age %dd%s" % (age_days, " STALE" if age_days > expiry else "")
            except ValueError:
                chk, age_note = None, "never checked, STALE"
            later = [f for d, f in comm_dates if chk and d > r["checked"]]
            if later:
                note = "%s | %d committed since (%s)" % (age_note, len(later), later[-1])
            else:
                note = "%s | nothing committed since" % age_note
        print("  %-4d %-11s %-11s %-38s %s" % (r["n"], r["status"], r["checked"], r["topic"][:38], note))

    nxt = max(r["n"] for r in rows) + 1
    print("\n  " + " · ".join("%d %s" % (tally[k], k.lower()) for k in states if tally[k]))
    print("  next number to assign: %d" % nxt)
    print("  expiry uses two clocks: %d days on Checked, AND anything committed after Checked." % expiry)
    print("  a row flagged on the commitment clock needs revalidation before it seeds a run,")
    print("  however recent its Checked date is.")
    for e in errors:
        print("  ERROR %s" % e)
    return 1 if errors else 0


# ----------------------------------------------------------------------

def main():
    C.update(load_config(_config_path(sys.argv[1:])))
    argv = [sys.argv[0]] + _strip_config_args(sys.argv[1:])
    cmd = argv[1] if len(argv) > 1 else "check"
    if cmd == "committed":
        sys.exit(check_committed())
    if cmd == "queue":
        sys.exit(check_queue())
    if cmd == "lint":
        rc = lint()
        print("\n-- committed set --")
        rc |= check_committed()
        sys.exit(rc)
    if cmd not in ("check", "build"):
        print(__doc__)
        sys.exit(2)
    scan, spent = generate()
    if cmd == "check":
        rc = diff(C["SCAN"].name, scan, C["SCAN"]) | diff(C["SPENT"].name, spent, C["SPENT"])
        sys.exit(rc)
    if "--write" not in argv:
        diff(C["SCAN"].name, scan, C["SCAN"])
        diff(C["SPENT"].name, spent, C["SPENT"])
        print("dry run. pass --write to apply.")
        sys.exit(0)
    stamp = datetime.date.today().isoformat()
    for path, new in ((C["SCAN"], scan), (C["SPENT"], spent)):
        if path.exists():
            C["BACKUPS"].mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, C["BACKUPS"] / ("%s.pre-build-%s.md" % (path.stem, stamp)))
        path.write_text(new, encoding="utf-8")
        print("  wrote %s" % path.name)
    sys.exit(0)


if __name__ == "__main__":
    main()
