# State Files

The pipeline remembers nothing between runs except what is in `state/`.
It never relies on chat history. Each file below starts life as an empty template in this
folder's `state-template/` directory.

## Set up once

Copy every file from `state-template/` into `state/` in your working folder.
A template whose feature is off in this profile says so on its first line; you can skip it.

This host cannot read files, so you keep them: when a step asks for a state file, paste it; when a step emits a block headed `SAVE AS`, `APPEND TO` or `EDIT IN`, apply it to the named file.

## What each file is for

| File | Kept by | In this pipeline |
|---|---|---|
| `rotation-log.md` | the pipeline | image and social variety across articles |
| `published-index.md` | the pipeline, plus you after publishing (the promote step) | every published article with its ID |
| `archive-index.md` | you | the pasteable archive list for hosts without archive search |
| `coverage-notes.md` | you | which series installments, themes and topics already exist |
| `improvement-plan.md` | the audit | proposed changes to the pipeline itself |
| `editorial-positions.md` | the pipeline | positions the author has committed to |
| `topic-queue.md` | the pipeline and discovery | parked topics, callable by number |
| `publication-targets.md` | you | external publications an article may be routed to |
| `open-decisions.md` | you, the pipeline counts flags | decisions only you can make; a run pauses at 3 flags |
| `discovery-log.md` | discovery | one entry per discovery run, append only |
| `article-metrics.md` | you, from the stats page | performance data discovery reads |
| `corpus-full.md`, `corpus.md`, `spent-evidence.md`, `corpus-aliases.tsv` | the promote step and `tools/corpus_tools.py` | what each article argues, and evidence already used |

## Rules that keep state trustworthy

- Never delete a row to "fix" a file. Rows move, gain a status, or are corrected in place;
  history stays.
- Keep `article-metrics.md` fresh. It is treated as stale after 60 days, and discovery says so when it is.
- Numbers you record as thresholds (in your profile's `empirical:` block) carry the date they
  were measured and the file they came from. A number without that is treated as a guess and
  is not applied.
- Run `python tools/corpus_tools.py lint` after editing any corpus or index
  file by hand.
