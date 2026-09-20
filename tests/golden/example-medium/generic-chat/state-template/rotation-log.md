# Rotation Log

Durable record of the 4 rotation axes. One table for every publication, newest at the top. The pools each axis draws from are listed at the end with the date each code was last used.

## Usage

| Concern | Step |
|---|---|
| **Read** | Production Step 4 (Images) performs the single read covering all 4 axes, over the last 12 rows. Production Step 6 (Distribution) consumes that carried-forward result and re-reads this file only when it runs standalone. The remediation pipeline reads it directly. |
| **Write** | Production Step 4 (Images) appends the run's row with its own axes filled and every later step's axes as `PENDING`. Production Step 6 (Distribution) edits that same row in place to complete `LI Hook` and `LI Structure`. The remediation pipeline appends a row with every axis it does not choose set to `N/A`. The end-of-run state writes confirm the row exists and is complete; they never write a second one. |

**Write discipline: append a row per run, then complete that row in place.** The current run's row is completed in place by the step that owns each axis. Prior rows are never rewritten or deleted. Every write is keyed on the run's date and slug: before appending, check whether that row already exists, and if it does, complete it instead, so a resumed run never duplicates a row.

On this host the assistant cannot edit this file. The append arrives as an `APPEND TO` block and each in-place completion as an `EDIT IN` block naming the row; the operator applies both here by hand, in order.

**A run that ends without its row complete is a defect.**

## Columns

| Column | Definition |
|---|---|
| `Date` | The run date, `YYYY-MM-DD`: the date the run folder was created. When the publish slot is known, note it in the last column. |
| `Slug` | Kebab-case short form of the article, matching the run folder `output/YYYY-MM-DD-<slug>/`. |
| `Pub` | `YOUR_PUBLICATION`, `YOUR_SECOND_PUBLICATION`, `external:<slug> (fallback <home-pub>)`, or `UNKNOWN`. |
| `Type` | `GENERAL`, `SERIES`, or either with `(remediation)`. |
| `Style` | Style code and name, `S1` to `S8`. Chosen by production Step 4 (Images). `N/A` when the run did not produce this axis. |
| `Palette` | Palette code and name, `P1` to `P8`. Chosen by production Step 4 (Images). `N/A` when the run did not produce this axis. |
| `LI Hook` | LinkedIn Hook Type code and name, `H1` to `H6`. Chosen by production Step 6 (Distribution). `PENDING` until that step completes the row. `N/A` when the run did not produce this axis. |
| `LI Structure` | LinkedIn Post Structure code and name, `T1` to `T5`. Chosen by production Step 6 (Distribution). `PENDING` until that step completes the row. `N/A` when the run did not produce this axis. |
| `Notes` | Anything worth carrying: overlay text, word count, audit score, the named accent of a palette that has none fixed. |

A blank cell means no evidence exists, not that the value is unused. `UNKNOWN` means unrecovered, not unused: never treat it as evidence that a value is available.

## Rotation rules

**Selection:** least recently used, over the last 12 rows.

**Repeat rule:** consecutive articles may share one axis per owner step, never both.

**Consecutive means consecutive in this log's date order, across every publication.** The log is deliberately not partitioned. `Pub` exists for later analysis; it never scopes the recency rule.

**Fit beats recency.** A code that does not fit the article is worse than a repeated one. A repeat chosen for fit states its reason in the last column.

---

## Log

| Date | Slug | Pub | Type | Style | Palette | LI Hook | LI Structure | Notes |
|---|---|---|---|---|---|---|---|---|

---

## Reference pools

`Last used` holds the date of the most recent row that used each code. It is updated in place by the step that fills that axis, in the same write as the row. Blank means never used in this log.

### Style (S1 to S8), owned by production Step 4 (Images)

| Code | Name | Last used |
|---|---|---|
| S1 | Photorealistic Conceptual | |
| S2 | Cinematic Atmospheric | |
| S3 | Bold Typographic | |
| S4 | Symbolic Minimalist | |
| S5 | Abstract Geometric | |
| S6 | Editorial Illustration | |
| S7 | Data Visualization Art | |
| S8 | Collage / Mixed Media | |

### Palette (P1 to P8), owned by production Step 4 (Images)

| Code | Name | Colors | Last used |
|---|---|---|---|
| P1 | Editorial Cobalt | Deep cobalt blue, warm cream, brass amber accent | |
| P2 | Burnished Clay | Terracotta, oxblood, soft sand | |
| P3 | Deep Forest | Forest green, sage, off-white | |
| P4 | Electric Citron | Chartreuse, charcoal, warm white | |
| P5 | Crimson Editorial | Deep crimson, charcoal, bone | |
| P6 | Plum Twilight | Aubergine, dusty rose, ink black | |
| P7 | Slate and Ember | Slate blue, charcoal, single ember orange | |
| P8 | Ink Monochrome with Accent | Near-black, warm white, one saturated accent (named per article) | |

### LinkedIn Hook Type (H1 to H6), owned by production Step 6 (Distribution)

| Code | Name | Last used |
|---|---|---|
| H1 | Challenge | |
| H2 | Specific Moment | |
| H3 | Surprising Data | |
| H4 | Curiosity Gap | |
| H5 | Confession | |
| H6 | Sharp Question | |

### LinkedIn Post Structure (T1 to T5), owned by production Step 6 (Distribution)

| Code | Name | Last used |
|---|---|---|
| T1 | Short Declarative | |
| T2 | Mini-Story | |
| T3 | Analytical Build | |
| T4 | Contrast | |
| T5 | List-in-Prose | |
