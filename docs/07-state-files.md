# State files

The pipeline remembers nothing between runs except what is in the state folder
(`profile.paths.state`, `state/` by default). No shipped host uses chat history as memory
(`conversation_memory: false`), so any session, in any tool, can pick up where the last one
stopped. Each rendered pipeline ships empty templates in `state-template/`; the rendered
`STATE-README.md` lists which ones that profile uses.

## The files

| File | Format | Written by | Discipline | Feature |
|---|---|---|---|---|
| `rotation-log.md` | a Log table, one row per article, plus reference pools with Last used | images step inserts the row; distribution completes it | current run's row completed in place; prior rows never rewritten | always |
| `published-index.md` | one table per series, one for other stories, and a Scheduled table | end-of-run writes; the promote step | append and promote; an article ID is never overwritten | `published_index` |
| `archive-index.md` | one line per published article | the operator | append | always (used on hosts without archive search) |
| `coverage-notes.md` | series installments, themes covered, topics taken | the operator | operator maintained | always |
| `editorial-positions.md` | positions the author has committed to, dated | end-of-run writes | append | `editorial_positions` |
| `topic-queue.md` | numbered rows: `# | Added | Topic | Status | Checked` | discovery kickoff; end-of-run writes | append; `Checked` advanced in place; never renumbered | `topic_queue` |
| `publication-targets.md` | external publications and their topics | the operator | operator maintained | `external_routing` |
| `open-decisions.md` | decisions only the operator can make, with flag counts | the operator; runs increment flags | flags incremented in place | `open_decisions` |
| `discovery-log.md` | one entry per discovery run, with an Outcome line to fill later | discovery kickoff | append only | discovery pipeline |
| `article-metrics.md` | per-article stats copied from the platform | the operator | operator maintained | discovery step 3 |
| `corpus-full.md` | one record per published article: thesis, positions, evidence spent | the promote step | append; generated files rebuilt from it | `corpus` |
| `corpus.md`, `spent-evidence.md` | generated summaries | `tools/corpus_tools.py build --write` | generated; never edited by hand | `corpus` |
| `corpus-aliases.tsv` | canonical evidence labels and patterns | the operator | operator maintained | `corpus` |
| `improvement-plan.md` | the habits log: findings that recur across drafts | the edit step and the audit | append; filed only at 3 recurrences in the last 5 drafts | always |

Every run also writes `run-status.md` into its own run folder: the step list with states,
plus `NEEDS` and `DEGRADED` sections. It is the resume point after an interruption.

## Rules

- **Never delete a row to fix a file.** Correct it in place, change its status, or append a
  correction. History is what makes coverage checks trustworthy.
- **Generated files are never edited by hand.** Edit the source file and rebuild.
- **State beats memory.** If a note in a file disagrees with a row, the row wins; if chat
  history disagrees with a file, the file wins.

## How to measure yours

**Every number in the example profile's `empirical:` block is an example.** They are marked
`asserted`, which means no template applies them as evidence and no trigger may depend on
them. They are there to show the shape of each key and to give you a starting point, not
because they are true of your writing. They came from one person's stories, and stylometry
in particular is close to a fingerprint: the figures that describe someone else's prose
describe nothing about yours.

This section is how you replace them. You do not have to do all of it, or any of it, before
your first article. The pipeline runs fine on asserted values; it simply declines to treat
them as findings.

### The prose fingerprint (`empirical.stylometry`)

The five voice rules exist because certain habits make writing read as generated. Which
habits matter for *you* is measurable, and the measurement is worth more than the default.

1. **Pick two sets** of your own published articles: the ones that did well and the ones
   that did not. Ten of each is plenty; five of each is enough to see a pattern.
2. **Count, per 1,000 words, in each set:** em dashes; antithesis constructions ("X is not
   A, it is B", "was never A", "not about A but about B"); questions directed at the reader;
   negations; and the share of paragraphs of three sentences or fewer.
3. **Compare the two sets.** Where they differ sharply, you have found something about your
   own writing. Where they do not, the rule is not doing work for you and you can relax it.

Count antithesis with a method that catches instances joined by a colon or a dash; a
sentence-boundary regex undercounts it, which is the single most common error here.

### Read ratio and view rate (`empirical.read_ratio`, `empirical.view_rate_claims`)

1. **Fill `article-metrics.md`** from your platform's stats page: one row per article with
   the date, title, and the platform's own metric columns. Twenty or more articles gives a
   meaningful sample; `empirical.sample_size_labels` sets what counts as meaningful,
   preliminary or anecdotal.
2. **Take the median, not the mean.** One story that went unusually well will drag a mean
   somewhere unhelpful, and a threshold set from that mean fires on everything else.
3. **A diagnostic is not a trigger.** A read ratio that tells you to look at an article is
   useful long before you have enough data to make it fire automatically.

### Audit thresholds (`empirical.audit_thresholds`)

These govern how harshly the audit scores sentence-length variation, hedge density,
specificity and pull-quote count. Run the audit on five or six pieces you already consider
good. If a check deducts on all of them, the threshold is wrong rather than the writing.

### Recording a measured value

A number becomes evidence only when it can say where it came from. Record it in the profile
with its sample size, its date and the file it is reproducible from:

```yaml
empirical:
  read_ratio:
    value: {diagnostic_below: 0.27, dataset_mean: 0.34}
    status: measured
    sample_size: 34
    as_of: "2026-10-01"
    source_file: article-metrics.md
```

Only then set anything that depends on it, such as `titles.swap_trigger`, which the schema
refuses to honour while its supporting value is asserted.

**Re-measure** when `article-metrics.md` has grown by half again, or when a threshold fires
on nearly every article. A trigger that fires on everything selects nothing.

A number you cannot reproduce from your own files stays `asserted`. The pipeline states the
rule it supports on editorial grounds and quotes no figure.
