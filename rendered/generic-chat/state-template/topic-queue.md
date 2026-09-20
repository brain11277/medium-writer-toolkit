# Topic Queue

Every topic that has been considered, and what became of it. Add one anytime; pull one whenever you are ready, in any order.

## Usage

| Concern | Step |
|---|---|
| **Read** | Discovery Step 1 (Input), to resolve a numeric reference such as "topic 7". Discovery Step 2 (Archive Gap), so sourcing does not re-surface a parked topic. The production orchestrator, to resolve a numeric reference at run start. |
| **Write** | Discovery Step 6 (Kickoff) appends a new `OPEN` row for any PIVOT with a deferral or any SKIP worth revisiting. The operator appends by hand anytime. When a production run reaches the human draft gate, the row that seeded it moves from `OPEN` to `COMMITTED`, with the run's slug in its note. The ground is claimed at that moment, not when the draft is finished, because the topic is spent for sourcing as soon as the author starts writing it. The promote step moves it to `PUBLISHED` once the article is live. |

**Write discipline: append; advance in place; never renumber.** Rows are appended. `Status` and `Checked` are advanced in place on an existing row. A row is never deleted and `#` is never reused or renumbered: the queue is a record, not only a to-do list, so a later run can see that ground was already covered and by what.

On this host the assistant cannot edit this file. A new row arrives as an `APPEND TO` block and a status change as an `EDIT IN` block naming the row number; the operator applies them here by hand.

## How to call a topic

Name it by number in the invocation, for example "topic 7". The number resolves to the topic text. A number that does not exist, or whose `Status` is not `OPEN`, halts rather than guessing.

## Columns and status values

`#` is a stable integer, never reused and never renumbered. `Added` is the date the row was created. `Checked` is the date the topic's displacement and saturation check last ran, or `never` for a hand-added topic. Detail for each topic sits in the Notes section below the table, keyed by number.

| Status | Meaning | Set when |
|---|---|---|
| `OPEN` | Available to pull. | On creation. |
| `COMMITTED` | A production run has claimed this topic: either a spine is written and the author is drafting, or a draft exists. The ground is spent for sourcing, but no article exists yet. | The human draft gate, and again at the end of a production run. |
| `PUBLISHED` | An article covering this exists and has an article ID, whether the pipeline wrote it or it predates the queue. | The promote step, after publication. |
| `RETIRED` | Displaced or saturated: somebody else took the ground. Do not return it to `OPEN` without an explicit override. | On evidence of displacement. |
| `DROPPED` | Decided against on the merits. | On a merits decision. |

`COMMITTED`, `PUBLISHED` and `RETIRED` are all closed for sourcing. `COMMITTED` exists so the status never claims more than is true: a piece being written, or drafted and unpublished, is committed, not published.

## Staleness

**A stored verdict expires on either of two clocks, whichever fires first.**

1. **Age.** A `Checked` date older than 90 days is stale.
2. **Commitment.** A verdict is stale the moment anything commits after its `Checked` date: any run folder in the committed set whose slot or run date is later.

On this host, apply both clocks by hand: list the run folders under `output/` that hold a draft, read the target slot or folder date of each, and compare with each open row's `Checked` date. Report the next number to assign as one more than the highest `#`.

**Age is not the clock that usually fires.** A recent verdict can already be dead because something committed after it was recorded.

**Revalidation is not a full re-run.** It is three steps: list the committed set; take every entry later than this topic's `Checked` date; answer in writing whether any of them occupies this topic's ground. Record the answer and stamp a new `Checked` date.

**A deferral states which of its grounds are time-limited, and when each expires,** written beside the ground. A ground that expires silently gets rediscovered at full cost.

Beyond that, the queue stores and Discovery validates. Pulling a topic runs the normal saturation, displacement and archive checks exactly as a fresh topic would.

---

## Queue

| # | Added | Topic | Status | Checked |
|---|---|---|---|---|

## Notes

One subsection per row that needs detail, headed `### #N`, newest last.
