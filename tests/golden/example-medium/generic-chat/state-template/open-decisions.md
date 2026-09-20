# Open Decisions

Decisions only the operator can make. One row per decision.

**Why this file exists.** Flagging is not a closure mechanism. A decision recorded inside the artifact it blocks can be re-flagged indefinitely at no cost; recorded here, it accumulates flags until it forces an answer.

## Usage

| Concern | Step |
|---|---|
| **Read** | The production orchestrator and the discovery orchestrator, before Step 1. |
| **Write** | Any step that meets a decision only the operator can make appends a row. Each run increments `Flags` in place on every row it would otherwise have re-flagged. The operator closes rows. |

**Write discipline: append; increment in place.** Rows are appended and never deleted. `Flags` is incremented in place and never reset. A row is closed by setting `Status` and writing the `Resolution`, never by removing it.

On this host the assistant cannot edit this file. A new row arrives as an `APPEND TO` block and each flag increment as an `EDIT IN` block naming the row; the operator applies them here by hand.

## The forcing rule

Every run reads this file before Step 1 and increments `Flags` on any row the run would otherwise have re-flagged.

- **A production run halts** before Step 1 on any row at `Flags` 3 or more, and puts the decision to the operator with its options already written out. It resumes on the answer. Replying `defer #N` adds a flag and continues.
- **A discovery run never halts on this.** It reports rows at or over the threshold in its output block and carries on.

The threshold is 3: the flag count at which flagging demonstrably stopped working.

**Closing a row:** set `Status` to `CLOSED YYYY-MM-DD` and write the decision in `Resolution`. Never delete a row, and never reset a flag count: the count is the record of how long the decision went unmade.

## Register

| # | Opened | Decision | What it blocks | Options | Flags | Status | Resolution |
|---|---|---|---|---|---|---|---|

`#` is a stable integer, never reused. `Status` is `OPEN` or `CLOSED YYYY-MM-DD`.

---

# Briefs

A row at or near the threshold gets a brief here, headed `## Brief: #N, <decision>`: the context, a table of options with cost and effect, and the single line the operator needs to say to answer it. Briefs stay after the row closes, as the record of the reasoning.
