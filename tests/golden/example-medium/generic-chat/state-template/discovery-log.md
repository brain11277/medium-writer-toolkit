# Discovery Log

Persistent record of discovery runs. Entries are appended, newest at the bottom.

## Usage

| Concern | Step |
|---|---|
| **Read** | Discovery Step 2 (Archive Gap), before any archive search: it reads the log's header plus the last five run entries, extracts a Prior-Run Carryforward block and passes it on; discovery Step 4 (Market) consumes that block and does not read this file itself. |
| **Write** | Discovery Step 6 (Kickoff) appends this run's entry to the end of the file, then verifies the append by re-reading the tail. The operator fills in `Outcome` later. |

The read is a soft dependency: an absent or empty log means an announced cold start, not a halt. **The write is not optional.** A discovery run that ends without appending an entry is a defect, and that includes a run whose only verdict is SKIP.

**Write discipline: append only.** Never rewrite, reorder or truncate an existing entry. The one exception is the `Outcome` line of an entry, which the operator fills in after the fact.

On this host the assistant cannot write this file. The entry arrives as an `APPEND TO` block; the operator adds it to the end of the file by hand and pastes the tail back when asked to verify.

## Entry fields

| Field | Definition |
|---|---|
| `Date` / `Mode` | Run date and `Mode 1` or `Mode 2`. |
| `Likely masthead` | Your Publication or Your Second Publication, or straddles. An editorial observation only; the production run makes the actual call. |
| `Scope` | The vetted topic, or the sourcing scope. |
| `Article type lean` | `GENERAL`, `SERIES`, or either. |
| `Verdict` | `WRITE`, `PIVOT` or `SKIP`. `DEFERRED` is a PIVOT held for a stated revisit date. |
| `Angle` | The recommended framing. On a PIVOT this is the viable version of the original idea. |
| `Adjacencies explored` | Each marked Productive, Unproductive or Mixed. This is what makes exploration compound instead of restarting. |
| `Saturation observations` | Carried forward into later runs' gap classification. |
| `Displacement findings` | Watchlist voices publishing the same angle within 90 days. |
| `Outcome` | Filled in by the operator after the fact. Unfilled means UNKNOWN, not "not pursued". |

## Entry format

```
## YYYY-MM-DD: [Mode 1 | Mode 2] Run

**Mode:** [Mode 1 | Mode 2]
**Likely masthead:** [Your Publication | Your Second Publication | straddles]
**Scope:** [the original topic, or the sourcing scope]
**Time horizon:** [for this week | for the next month | open-ended]
**Article type lean:** [GENERAL | SERIES | either]

### Candidates considered

- [Topic]: [one-sentence framing]

### Adjacencies explored

- **[Adjacency name]**: [Productive | Unproductive | Mixed]. [One sentence on what surfaced.]

### Saturation observations

- [Topic or domain] is [Heavy | Crowded | Shallow | Sparse | Open] at practitioner depth as of [run date]. [One supporting sentence.]

### Displacement findings

- [Voice]: [piece title], [date]. Influence on verdict: [skipped this angle | pivoted to differentiate | wrote despite displacement]

### Final recommendation(s)

**[Topic phrase]**: Verdict: [WRITE | PIVOT | SKIP]
Recommended angle: [the angle]
Rationale: [one or two sentences]
Series flag: [NONE | FLAGGED, with framing]

**Outcome:** [ ] Pursued [ ] Skipped [ ] Deferred, Date: ________

### Notes for future discovery runs

- [One to three bullets that should compound]

---
```

Discovery writes `Outcome` with every box empty and never fills it. An unfilled `Outcome` on an older entry means unknown, not "not pursued": never read an empty field as a decision.

---

## Standing configuration

### Hard exclusions (sealed editorial zones)

Zones no discovery run proposes a topic in. Each zone states its reason and its status. Review every 90 days and record the date here; an overdue review is reported by every run until it happens.

Last review: NEVER RECORDED

| Zone | Reason | Status |
|---|---|---|

### Preferred exploration directions

Directions the operator wants sourcing to lean toward, one per bullet.

### Known archive blind spots

Periods or topics the archive store is known not to cover, so an absence there is never read as open ground.

---

## Runs

Entries follow, oldest first.
