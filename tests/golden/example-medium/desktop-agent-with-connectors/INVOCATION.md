# Invocation Strings

Paste these into your AI assistant exactly as written, replacing the bracketed parts. Every
phrase here is one the rendered orchestrators accept. Override phrases are literal: only the
exact phrase counts.

Pipeline: `example-medium`, rendered for `desktop-agent-with-connectors`.

## Production: research, write, polish

A production run has two halves and **the article is yours to write, in between**.

Start a run (the orchestrator is `pipeline/production/00-orchestrator.md`):

```
Run the Medium pipeline on: [your topic]
```

The run researches the topic, checks it against your archive, writes a spine, and stops with a pause block. Write your draft from the spine, save it as `draft.md` in the run folder, then continue with:

```
Resume pipeline from Step 2 in output/YYYY-MM-DD-[slug]/
```

The second half edits what you wrote and produces the title, images, tags, social copy, audit and archive document.

A SERIES installment:

```
Run the Medium pipeline on: [your topic]
Article Type: SERIES
Series Position: [e.g., Part N of M]
```

A topic already parked in the queue (`state/topic-queue.md`):

```
Run the Medium pipeline on topic [N]
```

Optional inputs, one per line after the topic:

```
Article Mode: STANDARD or DEEP DIVE
Reader Level: Beginner or Intermediate or Expert
Tone Mode: Default or Fun
Author context: [your relevant vantage point]
Search anchor: [named entity from Discovery | SEARCH-EXEMPT]
Prior articles: [title + one-line summary]
Constraints: [anything to avoid, angle preference]
Closing CTA: FOLLOW / RELATED_LINK / NEWSLETTER
```

Resume a stopped run (the orchestrator reloads everything from disk):

```
Resume pipeline from Step [N] in output/YYYY-MM-DD-[slug]/
```

Re-run the SERIES topic check after revising the topic:

```
Resume pipeline from Step topic-check
```

Continue past an archive-scan duplicate halt (only these phrases count):

```
proceed past archive gate
override archive gate
```

Defer an open decision that paused the run (adds one flag and continues):

```
defer #N
```

After you publish, record the article so the next run's coverage check can see it:

```
promote [final title] in the published index
```

## Discovery: is this topic worth writing?

The orchestrator is `pipeline/discovery/00-orchestrator.md`.

```
Run discovery, Mode 1: [topic]
```

```
Run discovery, Mode 2: [optional scope]
```

Resume a stopped discovery run:

```
Resume discovery from Step [N]
```

Approve a series after a series flag (Mode 2):

```
Approve series on: [candidate name]. Re-run Step 5 in series mode.
```

A WRITE verdict ends with a kickoff script: paste it as the start of a production run.

## Remediation: fix and re-share a published article

The pipeline is `pipeline/remediation/00-remediation.md`. Give it the article and where it lives:

```
Run remediation on: [canonical URL of the published article]
Source: [path to the article's archive document or saved text, or paste it]
Re-share reason: [optional]
```

Remediation proposes edits and a re-share package. It asks before writing anything to the archive.

