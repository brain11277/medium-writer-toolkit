# Publication Targets

External publications an article can be submitted to instead of a home publication, matched by topic. The routing rule is the operator's: `GENERAL` defaults to an external target; `SERIES` defaults to a home publication.

## Usage

| Concern | Step |
|---|---|
| **Read** | Production Step 2 (Editor) picks the target when it infers the publication. Production Step 5 (Tags) routes tags to it. Production Step 6 (Distribution) routes community sharing by it. The production orchestrator records it in the COMMITMENT block and the Scheduled row. |
| **Write** | Operator maintained. No step writes this file. |

**Write discipline: operator maintained.** Only the operator edits this file. A run that finds a target inactive, closed or wrong reports it in its output for the operator to fix here; it never edits the table itself.

## Routing table

Match on the argument's center of gravity, not on the topic's surface vocabulary. Each row's `Notes` names its fallback home publication: one of `YOUR_PUBLICATION`, `YOUR_SECOND_PUBLICATION`.

| Topic | Primary | Secondary | Notes |
|---|---|---|---|

## Rules

- **Write the routing as `external:<slug> (fallback <home-pub>)`**, the same form the Scheduled table in `state/published-index.md` and the COMMITMENT block use.
- **Re-verify a target as active and open before first submission**, and read its own submission guidelines once. Record the date in the table below.
- **`SERIES` never routes here.** It publishes to `YOUR_PUBLICATION` by definition.
- **A target is a proposal, not a commitment.** The operator submits; an editor decides. The fallback is what the piece publishes under if the external editor declines, and the published-index row records whichever actually happened.
- **When no row fits**, infer the home publication from each publication's scope and say so, rather than forcing a match.
- **Never stop the run to ask** which target to use. Record the choice and its reason; the operator can change it before submitting.

## Submission status

| Publication | Submitted before | Outcome | Last verified |
|---|---|---|---|
