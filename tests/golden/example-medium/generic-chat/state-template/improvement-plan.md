# Improvement Plan

The single home for defects found in this pipeline and the fixes proposed for them. Advisory: nothing here changes a step until the operator adopts it and rebuilds.

## Usage

| Concern | Step |
|---|---|
| **Read** | The operator, before changing the profile or rebuilding. Production Step 7 (Audit) reads it to avoid re-filing a known item. |
| **Write** | Production Step 7 (Audit) appends an item when the audit finds a defect in the pipeline itself rather than in the draft. The operator appends items and advances their `Status` by hand. |

**Write discipline: advisory; append, operator advances status.** Steps only append new items. `Status` is advanced in place by the operator, and an item is never deleted: a rejected item is marked `REJECTED` with its reason, so it is not proposed again.

On this host the assistant cannot write this file. A new item arrives as an `APPEND TO` block; the operator adds it here by hand.

**A one-time bypass never becomes a standing rule** without an explicit, dated instruction from the operator.

A defect that needs a decision only the operator can make goes to `state/open-decisions.md`, not here.

## Status vocabulary

| Word | Meaning |
|---|---|
| `PROPOSED` | Filed, not yet reviewed. |
| `CONFIRMED` | Verified by opening the file and reading the text. |
| `DECIDE` | Not schedulable until the operator answers a question. |
| `ADOPTED` | Landed in the profile or a template, with the build that carried it. |
| `REJECTED` | Declined, with the reason. |

## Do this before the next publication

Items that block the next run, one per bullet, each pointing at its item below.

## Items

| # | Filed | Finding | Evidence | Proposed fix | Status |
|---|---|---|---|---|---|

`#` is a stable integer, never reused. `Evidence` names the file and the run folder the finding is reproducible from.
