# Editorial Positions

Standing editorial calls, original frameworks and operational learnings: the file that keeps judgments already made from being re-derived on every run.

## Usage

| Concern | Step |
|---|---|
| **Read** | Production Step 1c (Spine) performs the single read, so the author knows before writing which positions the piece touches, and carries a digest into the spine. Production Step 2 (Editor) finalises that digest against the finished draft. Production Step 7 (Audit) scores the draft against every standing position from that digest and does not re-read this file. |
| **Write** | The production orchestrator's end-of-run state writes, when the finished piece establishes a new standing position or explicitly reverses an existing one. |

**Write discipline: append only.** New positions are appended at the end of the file at the end of a run, in the entry format below. An existing entry is never edited or deleted: a reversal is a new entry that names what it reverses. Every append is keyed on the run's date and slug, so a resumed run never appends twice.

On this host the assistant cannot write this file. The new entry arrives as an `APPEND TO` block; the operator adds it to the end of the file by hand.

The operator may edit the seeded sections above the appended entries at any time.

---

## Author vantage point

The experience and angle the author writes from, in a few sentences. Filled in by the operator.

## Standing editorial positions

The calls every article is held to. One bullet each, stated as a claim, not a topic.

## Original frameworks

Named frameworks or terms the author coined, one per bullet, with a one-line definition.

## Operational cautions

Things a run has learned the hard way about the tools, sources or platforms, one per bullet, each with the rule it implies.

## Appended positions

Each entry uses this shape, newest last:

```
### Appended YYYY-MM-DD: new standing position
**Position:** [the standing claim, one or two sentences]
**Established by:** [run folder slug, and the article's title]
**Reverses:** [the earlier position it reverses or re-scopes, quoted, or "none"]
**Scope:** [where the position applies and where it does not]
```
