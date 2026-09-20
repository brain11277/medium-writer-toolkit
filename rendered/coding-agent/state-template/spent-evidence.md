# Spent Evidence

**GENERATED FILE. Do not hand-edit anything below this preamble.** Derived from the Spent field of every record in `state/corpus-full.md`. To fix a count, add or widen a pattern in `state/corpus-aliases.tsv` and rebuild; never fix a count here.

Rebuild with `python3 tools/corpus_tools.py build --write`; verify with `python3 tools/corpus_tools.py check`.

## Usage

| Concern | Step |
|---|---|
| **Read** | Production Step 1b (Archive Scan) greps it for each proposed source before the draft uses it. |
| **Write** | Generated only, from `state/corpus-full.md`, with `state/corpus-aliases.tsv` grouping differently worded mentions of one source. |

**Write discipline: generated.** Everything from the first section heading down is regenerated and replaced as a whole. This preamble is preserved verbatim across rebuilds.

**Why this exists:** a hand-maintained list of used evidence is always incomplete, which is how the same figures get re-spent across articles. Counting is alias-driven because one source is worded differently every time.

**Scope:** studies, surveys, named researchers and specific figures. Tool and framework names are subject matter, not evidence, and the stoplist excludes them.

## Hard exclusion: spent two or more times (0 items)

A third use reads as a tic. Do not re-spend these without an explicit override.


## Spent once (0 items)

**Do not read this section. Grep it** for a specific proposed source before using it:

```
grep -i '<proposed source>' state/spent-evidence.md
```

Available with a stated reason; a second use is the last one.

