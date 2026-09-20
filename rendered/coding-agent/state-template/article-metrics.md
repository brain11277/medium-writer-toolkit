# Article Metrics

Per-article performance, captured by hand from the stats page. One row per published article.

Last updated: NEVER

## Usage

| Concern | Step |
|---|---|
| **Read** | Discovery Step 3 (Performance), to ground a verdict in how comparable articles performed. |
| **Write** | Operator maintained, from Medium's statistics. No step writes this file. |

**Write discipline: operator maintained.** The operator re-captures the whole table from the stats page and updates the `Last updated` line in the same edit. Rows are keyed on the article ID and match the published tables of `state/published-index.md` one to one.

**Staleness.** The table is stale when `Last updated` is more than 60 days old. A stale table is reported, never silently used.

## Read this before using any number here

- **Presentations** are the times a story was shown to a reader. **Views** are opens. **Reads** are the platform's read-completion count.
- **View rate**: view rate (Views divided by Presentations). **Read ratio** is Reads divided by Views.
- A value the platform reports abbreviated (for example `1.2K`) is flagged `~` and is not exact. Never treat a `~` row as precise.
- `-` means the platform reported no figure. A blank means not captured.
- **Sample size decides what a pattern may be called:** 20 or more articles is meaningful, 10 or more is preliminary, fewer than 10 is anecdotal.

## Full catalog

| Date | Title | Pub | Type | Article ID | Presentations | Views | Reads | View rate | Read ratio | Earnings | ~ |
|---|---|---|---|---|---|---|---|---|---|---|---|

`Pub` is `YOUR_PUBLICATION`, `YOUR_SECOND_PUBLICATION`, `external:<slug> (fallback <home-pub>)`. `Type` is `GENERAL`, `SERIES`.
