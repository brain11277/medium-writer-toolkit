# Published Index

**The authoritative list of every published story.** This file, not the archive store and not the metrics file, is what a coverage check reads for article IDs and dates. For what an article argues, read `state/corpus.md`.

Seed it once from Medium's own list of your published stories, captured to the end of the list, then keep it current through the promote step below. **Counts are not restated in prose here.** A hand-maintained total goes stale silently and is then read as authoritative; each section header carries its table's count and is updated in the same write as its rows.

`state/corpus-full.md` must hold one record for every row in the published tables below, with the same date, and no record without a row. On this host that cross-check runs by hand: compare the Article ID column of every published table with the record headers in `state/corpus-full.md`, in both directions, and list every mismatch.

## Usage

| Concern | Step |
|---|---|
| **Read** | Production Step 1b (Archive Scan) reads this file first, before any archive or web search, and supplies each cross-link's article ID from it. Discovery Step 2 (Archive Gap) reads it for every coverage and absence claim. The promote step reads the Scheduled table to find the row it completes. |
| **Write** | The production orchestrator's end-of-run state writes append one row to the Scheduled table for every run. The promote step, run after the piece is live, moves that row into its published table with the real publish date and the article ID, and appends the article's record to `state/corpus-full.md`. The operator re-captures from the platform after publishing. |

**Write discipline: append and promote.** Rows are appended, and a Scheduled row is promoted into a published table exactly once. An article ID, once recorded, is never overwritten, and a row is never deleted except by its own promotion. Every write is keyed on date and slug: a resumed run checks for its row before appending.

On this host the assistant cannot write this file. The Scheduled row arrives as an `APPEND TO` block and each promotion as an `EDIT IN` block; the operator applies them here by hand.

## Rules

- **Coverage checks read this file first.** Search is corroboration and full-text detail only, never the basis for an absence claim.
- **Titles are the match surface.** A title match is direct coverage until a full read proves the thesis differs. A near miss on subject still requires reading the article before anything is called open.
- **Refresh after publishing.** A stale index reintroduces exactly the failure this file exists to end: a finished article reported as open ground.

## URLs

The `Article ID` column links to `https://medium.com/p/<id>`, which is canonical and stable when a title or slug changes. Record the short form.

Publication values: `YOUR_PUBLICATION`, `YOUR_SECOND_PUBLICATION`, `external:<slug> (fallback <home-pub>)`.

## The COMMITMENT block

Every production run ends its `publish-checklist.md` with a machine-readable block, written before any other checklist content, one field per line, exactly as named:

```
COMMITMENT
Slug:         [the folder name under output/]
Article Type: [GENERAL | SERIES]
Publication:  [YOUR_PUBLICATION | YOUR_SECOND_PUBLICATION | external:<slug> (fallback <home-pub>)]
Lifecycle:    [DRAFTED | SCHEDULED | PUBLISHED]
Target slot:  [YYYY-MM-DD | UNASSIGNED]
Article ID:   [the article ID | NONE]
```

- **Lifecycle** is `DRAFTED` when the piece is written but not dated or published, `SCHEDULED` when a slot is set, and `PUBLISHED` only after the promote step has recorded a real article ID.
- **Target slot** is `UNASSIGNED` when no date is set. It is never omitted and never blank.
- **Article ID** is `NONE` until the platform publishes the piece.

A run folder with a draft counts as committed ground whether or not it has a block. A `DRAFTED` or `SCHEDULED` folder must have a row in the Scheduled table below; a `PUBLISHED` folder must have its ID in a published table; no slot may be claimed by two folders.

On this host, check the committed set by hand: open each run folder under `output/` that holds a draft, read its `COMMITMENT` block, and test the three rules above against this file.

## Scheduled, not yet published

Rows here have no article ID, because the ID does not exist until the platform publishes the piece. A row leaves this table only through the promote step, which records the article's **real** publish date, not the scheduled one.

**`UNASSIGNED` is a valid Scheduled value.** It means the piece is committed but has no date yet: written, audited and awaiting a slot. It is not the same as uncommitted, and a row carrying it counts as occupied ground for every saturation, displacement and coverage check. Every production run writes a row here, so a finished piece can never be absent from this table because nobody chose a date for it.

**Scheduled dates are not publish dates.** Pieces often go live on a different day than scheduled. Never copy the Scheduled value into a `Date` column.

| Scheduled | Title | Publication |
|---|---|---|

## Your Weekly Series installments (0)

| Date | Title | Publication | Article ID |
|---|---|---|---|

## All other published stories (0)

| Date | Title | Publication | Article ID |
|---|---|---|---|

## Capture notes

Anything worth knowing about how this index was captured or corrected, dated, newest last.
