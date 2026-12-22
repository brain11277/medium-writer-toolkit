---
name: medium-writer-toolkit
description: >-
  A Medium article pipeline where the author writes and the assistant does everything around
  the article. Use it to vet a topic before writing (discovery), to research a topic and hand
  back a spine (thesis, outline, evidence map) to write from, to edit a finished draft into a
  numbered edit sheet, to produce titles, subtitle and SEO fields, image prompts, tags and a
  distribution package, to audit the result and archive it, and to fix and re-share an article
  already published (remediation). The assistant never writes the article itself.
when_to_use: >-
  The user wants to plan, research, edit, title, tag, illustrate, distribute or audit a Medium
  article, vet an article topic, or fix a published Medium article. Not for producing article
  prose: that part is the author's.
---

# medium-writer-toolkit

The article is the author's to write. This skill runs everything around it: research before
the draft, editing and packaging after it.

**Hard rule: never write the article.** Not a paragraph, not an opening, not a "rough version
to react to". If the author asks for that, say this skill does not do it and offer the spine or
an edit pass instead. The steps state the same rule at each point it matters. The one
documented exception is packaging copy (titles, captions, social posts, long-form social
editions), which the distribution step labels in its own output.

## Where things are

Everything below is relative to this skill's folder.

| Path | What it is |
|---|---|
| `RUNBOOK.md` | how a normal week runs, and what to do when a run stops |
| `INVOCATION.md` | every phrase the orchestrators accept |
| `production/00-orchestrator.md` | topic to a publish-ready article package, in two halves |
| `discovery/00-orchestrator.md` | is a topic worth writing, and at what angle |
| `remediation/00-remediation.md` | fix and re-share a published article |
| `state-template/`, `STATE-README.md` | empty state files and what each one is for |
| `tools/corpus_tools.py` | the coverage tool the steps call (Python 3, standard library only) |
| `SETUP-PROMPT.md` | an interview for building a profile of the author's own |

## First use: set up the working folder

The steps read and write paths relative to the author's writing folder, not this skill's
folder. Do this once, in the folder the author wants to work in, and ask before overwriting
anything that already exists:

1. Create `pipeline/` and copy `production/`, `discovery/` and `remediation/` into it.
2. Create `state/` and copy the contents of `state-template/` into it.
3. Copy `tools/` to `tools/`.
4. Tell the author that the voice rules, pools and numbers in the steps come from a worked
   example profile, not from them, and point them to `STATE-README.md` for replacing the
   numbers with their own.

If `pipeline/`, `state/` and `tools/` already exist, setup is done. Never replace a file in
`state/`: it holds the author's history.

## Running it

Match the request to a phrase in `INVOCATION.md`, then open the orchestrator it names and
follow it step by step. The common ones:

- "Run the Medium pipeline on: [topic]" starts production. It researches, scans the archive,
  builds `spine.md`, then **stops**. That stop is the design, not a failure: the author writes
  `draft.md` from the spine.
- "Resume pipeline from Step 2 in output/YYYY-MM-DD-[slug]/" picks up once `draft.md` exists.
  The second half edits what the author wrote, then does titles and SEO, images, tags,
  distribution, the audit and the archive.
- "Run discovery, Mode 1: [topic]" vets a topic and, on a WRITE verdict, ends with a kickoff
  script for production.
- "Run remediation on: [URL]" proposes fixes and a re-share package for a published piece.

Every run writes to `output/YYYY-MM-DD-[slug]/`, including `run-status.md`. Resume from disk;
nothing depends on memory of an earlier session. Never publish, post or email anything: the
author ships.

## Limits worth saying up front

- The settings are fixed at build time. `SETUP-PROMPT.md` produces a profile, but turning that
  profile into new steps needs the source toolkit's `build.py`, which this skill does not
  include. Without it, the author can still edit the step files directly.
- Most platform facts in the steps are one writer's observations, not first-party sources.
  Treat the numbers as starting points.

Licensed under the Business Source License 1.1; see `LICENSE.md`. Using the skill for your own
writing, including paid writing, is permitted. Offering it to others as a product or service
needs a commercial licence.
