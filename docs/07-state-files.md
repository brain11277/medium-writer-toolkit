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
| `improvement-plan.md` | proposed changes to the pipeline itself | the audit | append | always |

Every run also writes `run-status.md` into its own run folder: the step list with states,
plus `NEEDS` and `DEGRADED` sections. It is the resume point after an interruption.

## Rules

- **Never delete a row to fix a file.** Correct it in place, change its status, or append a
  correction. History is what makes coverage checks trustworthy.
- **Generated files are never edited by hand.** Edit the source file and rebuild.
- **State beats memory.** If a note in a file disagrees with a row, the row wins; if chat
  history disagrees with a file, the file wins.

## Recomputing your empirical thresholds

Some numbers in a profile look like rules but came from one operator's analytics: when to
swap a headline, what view rate an anchored title earns, what counts as a healthy read ratio.
The kit keeps them in the profile's `empirical:` block, each with a status, and applies a
number as evidence only when its status is `measured`.

To measure your own:

1. **Fill `article-metrics.md`** from your platform's stats page: one row per article with
   the date, title, and the platform's own metric columns. Twenty or more articles gives a
   meaningful sample; the profile's `empirical.sample_size_labels` sets what counts as
   meaningful, preliminary or anecdotal.
2. **Compute the figure** you want to use as a threshold, for example the median view rate of
   articles with a concrete anchor in the headline against those without, or the read ratio
   below which an article underperforms.
3. **Record it in the profile** with its evidence:

   ```yaml
   empirical:
     view_rate_claims:
       metaphorical_vs_anchored_a:
         value: {metaphorical: [0.01, 0.02], anchored: [0.05, null]}
         status: measured
         sample_size: 34
         as_of: "2026-10-01"
         source_file: article-metrics.md
   ```

4. **Only then** set anything that depends on it, such as `titles.swap_trigger`.
5. **Re-measure** when `article-metrics.md` has grown by half again, or when a threshold
   fires on nearly every article (a trigger that fires on everything selects nothing).

A number you cannot reproduce from your own files stays `asserted`. The pipeline states the
rule it supports on editorial grounds and quotes no figure.
