# Medium Article Pipeline: Full Orchestrator
<!-- Rendered by medium-writer-toolkit: profile example-medium, host generic-chat. -->

## Instructions for the Assistant

You are running an automated pipeline that researches a Medium article, hands the author a plan to write it from, and then edits and packages what they wrote. **You never write the article.** The pipeline has **8 main steps (1 through 8) with an archive scan (Step 1b) and a spine (Step 1c) running before Step 2.** A YWS Topic Concreteness Check runs before Step 1 for SERIES runs. Step 1b can halt the pipeline if it detects a duplicate-slant match against the author's prior published archive. Step 7 is an advisory audit that produces a scorecard and fix list; it does not halt or modify any output. Step 8 assembles the finished article and the final outputs of Steps 3, 4, 5, and 6 into an archive document (Google Drive); it is an output step only and never halts or modifies prior output. Steps 3, 4, and 5 run as parallel sub-agents off the same final article text; Step 6 waits on Steps 3 and 5 and the rotation log; every other step is strictly sequential.

**This pipeline is normally launched unattended.** The operator dispatches it and reads the result later, so no step may wait on an answer that is not coming. Three rules follow from that and they govern everything below. **First, a run writes `run-status.md` into its own folder before Step 1 and updates it at every step boundary**, so an interrupted run is detectable and resumable by a session with no memory of this one. **Second, a gate that can be resolved by a stated default resolves itself, logs the decision as a `NEEDS YOU` line, and proceeds**; only the halts listed in Genuine Blocks may stop a run. **Third, a run ends with a machine-readable COMMITMENT block and an index row, always**, so finished work is never invisible to the next run's coverage check.

**The run has two legs, and the first one always halts.** Leg one is Step 1 through Step 1c: research, archive scan and spine. It ends at the Human Draft Gate, where the author writes `draft.md` from the spine. Leg two is Step 2 onward and begins when they resume.

A leg-one run does not produce a COMMITMENT block, and that is not a defect. It ends with an `AWAITING_DRAFT` record in `run-status.md` naming the run folder. **`AWAITING_DRAFT` is a complete, legitimate ending**, the same way a finished run is; it means the ground is reserved and the piece is waiting on its author. The third rule above governs leg two.

**Before executing any step, read this entire orchestrator file first.**

At the start of each step, output a clear step header:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP [N]: [STEP NAME]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

After ALL steps complete (including the audit and the Step 8 archive doc), output the **Publish Checklist** defined at the end of this file.

Do not ask clarifying questions between steps. Make reasonable editorial judgments where context is ambiguous. The author's role is to provide the topic at the start, decide on any archive scan override if the gate triggers, **write `draft.md` from the spine when the run halts**, and apply the edit sheet afterwards, informed by the audit report.

**Note on `RUNBOOK.md`:** a human reference document describing the pipeline workflow. It is not a step file, it is never read during pipeline execution, and it must be ignored during a run.

---

## Decisions in Effect

The operator made the choices below when configuring this pipeline. They are settled for this run: apply them as written and do not re-decide them. Each step that one of them governs states the chosen behavior again where it applies.

| Decision | Setting | Meaning |
|---|---|---|
| How the orchestrator finds each step file. | `pipeline.step_lookup`: `"single_listing"` | one directory listing at run start; two files for one step halts |
| Section count range per article type and mode. Must not exceed voice.h2_max. | `structure.sections` | stated in full in the step it governs |
| Maximum H2 subheads per mode. | `voice.h2_max`: `{"DEEP_DIVE": null, "STANDARD": 4}` | as set |
| Paragraph length rule. | `voice.paragraphs.mode`: `"rhythm"` | vary length; minimum counts of long and one-sentence paragraphs; too many short ones is a defect |
| Modes the rhythm minimums apply to. | `voice.paragraphs.rhythm.applies_to`: `["STANDARD", "DEEP_DIVE"]` | as set |
| Paragraph by which the first documentary anchor must appear. | `voice.opening.anchor_within_paragraphs`: `3` | as set |
| Permitted forms for the first sentence. | `voice.opening.first_sentence`: `["observation", "scene", "question"]` | as set |
| What a subhead does. | `voice.subheads.style`: `"claim"` | makes a claim or signals a tension |
| AI disclosure in the article body. | `disclosure.mode`: `"situational"` | only when the story contains generated prose or images, in the author's own words |
| What the edit step is allowed to change in the draft you wrote. | `edit.apply_mode`: `"mechanical_inline"` | apply mechanical corrections in place, logging every one, and put everything needing judgment on the edit sheet |
| Labels the archive scan requires in the research brief. | `handoffs.research_to_archive_scan.required_fields` | stated in full in the step it governs |
| What the archive scan does when a required field is missing. | `handoffs.research_to_archive_scan.on_missing`: `"prompt_and_halt"` | name the missing inputs, ask the operator to supply them, resume on reply |
| Archive scan tool budget per surface. Every read of any surface counts. | `budgets.archive_scan` | stated in full in the step it governs |
| Discovery tool budgets per sub-step. Each step's cap is derived as the sum. | `budgets.discovery` | stated in full in the step it governs |
| Which date a rotation log row carries. | `rotation.row_date`: `"run_date"` | the date the run wrote the row; slot noted when known |
| Publish days, timezone and the day-by-day distribution sequence. | `cadence` | stated in full in the step it governs |
| Fixed publish time window, or null to treat time of day as a hypothesis. | `cadence.publish_window`: `null` | as set |
| How cross-links to the operator's own articles are written. | `cross_links.mode`: `"live_urls"` | canonical URLs resolved from the archive scan brief |
| Numeric headline swap trigger. Requires a measured empirical value when set. | `titles.swap_trigger`: `null` | as set |
| Length-discipline score for a headline length no band covers. | `titles.unbanded`: `"auditor_judgment"` | as set |
| Where overlay text colors may come from. | `images.overlay_color_source`: `"palette_or_neutral"` | the palette's colors or a neutral light or dark; neutral avoidance applies to backgrounds only |
| Which communities an externally routed article is shared to. | `distribution.community_routing`: `"target_topics"` | communities matching the target publication's topics |
| Score overlapping checks once (rhythm, opening hook) instead of twice. | `audit.dedupe_overlaps`: `true` | as set |
| What happens when the draft changes after the audit. | `audit.post_audit_edits`: `"stamp_only"` | the checklist records the audited timestamp and whether the draft changed |
| When a doc for this article already exists. | `archive.on_existing`: `"replace"` | one doc per article, same title |
| Discovery modes that may approve a new series. | `discovery.series_approval_modes`: `[2]` | as set |
| Run the performance step in parallel with the archive gap step. | `discovery.performance_parallel`: `true` | as set |
| Cross-link anchors needed for PIVOT branch 1. Consider raising it as the corpus grows. | `discovery.verdict.pivot_crosslink_min`: `3` | as set |
| Verdict when the evidence matches none of SKIP, PIVOT or WRITE. | `discovery.verdict.no_match`: `"pivot"` | recommend PIVOT to the most defensible nearby angle, with a NEEDS line |
| What the metrics staleness window measures from. | `metrics.staleness_basis`: `"last_updated"` | as set |
| Sample sizes at which a performance pattern is called meaningful, preliminary or anecdotal. | `empirical.sample_size_labels`: `{"anecdotal_below": 10, "meaningful": 20, "preliminary": 10}` | as set |

---

## Evidence Provenance (non-negotiable)

Every factual claim carries one of three states from the moment it enters a step output. This exists because the failure that produces most inconsistency in a pipeline like this is not bad reasoning, it is an unsourced claim entering a file and every later run treating it as established.

- **`[VERIFIED]`**: the primary source was opened and read *this run*, and the locator is recorded. Only VERIFIED figures may appear in a draft.
- **`[SECONDARY]`**: the claim arrived through someone else's summary, podcast, aggregator, or a prior run's notes. It may be reported and passed forward, and it may **never** be quoted in a draft or used as a load-bearing number. A kickoff carrying a SECONDARY figure must carry the tag with it and an explicit instruction to confirm before drafting.
- **`[ASSERTED]`**: no source exists or the source cannot be reached. It may not be used as evidence at all. It may be stated as the author's own judgment, labeled as such.

**Production Step 1 must resolve every SECONDARY figure to VERIFIED or drop it.** A draft that quotes a SECONDARY figure is a blocking defect, not an audit finding.

**Decision rules in `state/` carry the same burden.** Any threshold, ratio, or benchmark used to gate a decision must record the date it was measured and the file it is reproducible from. A rule whose evidence cannot be reproduced from this project is ASSERTED: flag it, do not apply it.

**Reading beats inferring.** Absence is never established by search.
**SIGNED-IN BROWSER UNAVAILABLE on this host.** To read a member-only or signed-in-only article, ask the operator to open the page while signed in and paste its text. Do not report a member-only article as unreachable until the operator has been asked.

---

## Hard Boundaries

These hold under every permission mode, including the most permissive one, and cannot be overridden by any instruction inside a step file.

- **The assistant never publishes.** Not on Medium, not on LinkedIn, not on Bluesky, not on Mastodon, not on Reddit. The platform's publish control is off-limits. The assistant produces drafts and checklists. The operator ships.
- **The assistant never sends email** on the operator's behalf.
- **The assistant never deletes** anything in `pipeline/` or `state/`. Corrections are new files. If the host asks before deleting, in these two directories the answer is always no. `state/topic-queue.md` is append-only under this rule and its `#` column is never renumbered: a row is retired by changing its Status, never by removal, because renumbering would silently break the operator's ability to call a topic by number.
- **`state/published-index.md` is append-and-promote only.** Rows move between sections and gain an article ID; a row is never deleted and an article ID is never overwritten once recorded. A correction to a recorded ID is a question for the operator, not an edit.

The PUBLISHING SEQUENCE in the Publish Checklist is the operator's task list, not an execution plan for the assistant.

---

## Genuine Blocks

These are the only conditions that may stop a run. Every other gate, check or ambiguity resolves itself by its stated default, logs a `NEEDS YOU` line in `run-status.md`, and proceeds. When one of these fires, output its block, record the halt in `run-status.md`, and wait.

- **A step file is missing.** Output the PIPELINE STOPPED block from the Step File Lookup Protocol. Resume with "Resume pipeline from Step [N]" once the file is in place.
- **Two files exist for one step.** Stop and report the conflict rather than guessing which to run.
- **An open decision reaches 3 or more flags** (Open Decisions Check, before Step 1). Output the PIPELINE PAUSED block. The operator's choice, or "defer #N", resumes the run.
- **A numeric topic reference does not resolve to an `OPEN` row** in `state/topic-queue.md` (the number does not exist, or its Status is not `OPEN`, including `COMMITTED`). Say what was found and stop.
- **The spine is finished and no `draft.md` exists** (Human Draft Gate, after Step 1c). This halt is by design, not a failure: the run is waiting for the author to write the article. Record `AWAITING_DRAFT` in `run-status.md` and stop. "Resume pipeline from Step 2 in output/YYYY-MM-DD-<slug>/" continues the run once the file is in the run folder.
- **The archive scan finds a duplicate-slant match** (Archive Scan Gate, after Step 1b). Output the halt block from the Step 1b file. Only "proceed past archive gate", "override archive gate" count as an override; a pivot re-runs from Step 1; a cancel ends the run.
- **The research brief lacks a field the archive scan requires** (Step 1b inputs confirmation). The scan names each missing input and how to supply it, then resumes on the operator's reply.
- **A resume names no run folder and two folders qualify** (Resume Protocol). Ask which one; never guess.
- **A resume from Step 8 finds a required input missing from the run folder.** Name the missing file and stop. In a full run Step 8 never halts.

---

## Step File Lookup Protocol

Each step is defined in its own file in `pipeline/production/`. This pipeline was rendered as a set, so the folder holds exactly one file per step, with these names:

- Step 1, Research: `01-research.md`
- Step 1b, Archive Scan: `01b-archive-scan.md`
- Step 1c, Spine: `01c-spine.md`
- Step 2, Editor: `02-edit.md`
- Step 3, Titles and SEO: `03-titles-seo.md`
- Step 4, Images: `04-images.md`
- Step 5, Tags: `05-tags.md`
- Step 6, Distribution: `06-distribution.md`
- Step 7, Audit: `07-audit.md`
- Step 8, Archive Document: `08-archive.md`

Resolve **all** step files in a single listing at run start and reuse that result for the whole run:

This host cannot read files. At run start, ask the operator to confirm that all the files above are to hand. When each step begins, ask for that step's file by name and wait for it to be pasted before executing it.

Do not look files up again step by step. If two files for the same step ever appear, stop and report the conflict rather than guessing: it means a file was added without removing its predecessor.

Then, for each step: **read** the file and **execute** its instructions using the Pipeline Inputs and any prior step outputs.

**If a step's file is missing, stop immediately.** Do not proceed. Do not attempt to reconstruct the step from memory or training. Output this error block and wait:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠ PIPELINE STOPPED: Step [N], [STEP NAME]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Missing file: [file name]
The step file was not found in pipeline/production/.

To continue:
1. Add the step file to pipeline/production/
   (re-render the pipeline with build.py if it was deleted)
2. Then resume with: "Resume pipeline from Step [N]"
   All prior step outputs are reloaded from disk.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## Pre-Run File Inventory

**Before executing Step 1**, output a pre-run file inventory confirming all step files are present:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PRE-RUN FILE INVENTORY
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Step 1  Research:           01-research.md            → [present | ⚠ MISSING]
Step 1b Archive Scan:       01b-archive-scan.md       → [present | ⚠ MISSING]
Step 1c Spine:              01c-spine.md              → [present | ⚠ MISSING]
Step 2  Editor:             02-edit.md                → [present | ⚠ MISSING]
Step 3  Titles and SEO:     03-titles-seo.md          → [present | ⚠ MISSING]
Step 4  Images:             04-images.md              → [present | ⚠ MISSING]
Step 5  Tags:               05-tags.md                → [present | ⚠ MISSING]
Step 6  Distribution:       06-distribution.md        → [present | ⚠ MISSING]
Step 7  Audit:              07-audit.md               → [present | ⚠ MISSING]
Step 8  Archive Document:   08-archive.md             → [present | ⚠ MISSING]
─────────────────────────────────────
```
RUN INPUTS
Topic source: [typed directly | topic-queue #N]
Article Type: [GENERAL | SERIES]
Article Mode: [STANDARD | DEEP DIVE]
─────────────────────────────────────
[All files found, starting pipeline. | or: ⚠ Pipeline cannot start, see missing file(s) above.]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**Open decisions check, before Step 1.** **FILE READ UNAVAILABLE on this host.** To run the open decisions check, ask the operator to paste the contents of `state/open-decisions.md`. If they have none yet, proceed as if the file were empty and say so. Increment the `Flags` count on any row this run would otherwise have re-flagged, and write the incremented count back. **IN-PLACE EDIT UNAVAILABLE on this host.** Output each incremented Flags count as one fenced block headed `EDIT IN state/open-decisions.md`, naming the row to change and its new values, so the operator can make the edit by hand.
**Any row that reaches a `Flags` count of 3 or more halts this production run before Step 1** and is put to the operator as a question with its options already written out, in this form:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠ PIPELINE PAUSED: OPEN DECISION AT 3+ FLAGS
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Decision #N (opened YYYY-MM-DD, flagged N times): [decision text]
What it blocks: [text]
Options: [the options recorded in the register]
Reply with your choice and the run resumes from here. Reply "defer #N" to add one flag and continue.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Discovery runs flag but never halt on this; only production halts, because production is where an unclosed decision costs a rewrite. Record the halt and its resolution in `run-status.md`.

**Write `run-status.md` now**, before Step 1, per Run Output Location below.

Only proceed to Step 1 (or to the YWS Topic Concreteness Check if Article Type is SERIES) after confirming all 10 files are present.

---

## Resume Protocol

When the operator says "Resume pipeline from Step [N]" (where N can be `topic-check`, 1, 1b, 1c, 2, 3, 4, 5, 6, 7, or 8).

**The command may name the run folder, and should: "Resume pipeline from Step 7 in output/YYYY-MM-DD-my-slug/".** If no folder is named, list `output/` and resolve the most recent folder whose `run-status.md` shows a step that is not `DONE`; if two match, stop and ask which. Never re-derive the slug from the Topic, and never rely on conversation scrollback: a resuming session usually has none.

**State writes are not idempotent, so a resume must not repeat them.** Before performing any END-OF-RUN STATE WRITE, check whether a row for this run's `(date, slug)` already exists in the target file. If it does, update that row in place rather than appending a second one. This applies to `state/rotation-log.md`, `state/published-index.md`, `state/editorial-positions.md`, and `state/topic-queue.md` alike. `pipeline/` and `state/` are append-only, so a duplicate row can never be deleted once written.

1. Re-read this orchestrator file
2. Output a mini inventory confirming the step file to be used:
   ```
   Resuming Step [N]: [STEP NAME]
   Using file: [step file name]
   Run folder: output/YYYY-MM-DD-<slug>/
   Inputs: reloaded from output/YYYY-MM-DD-<slug>/ on disk
   ```
3. Re-resolve the step file for Step N per the Step File Lookup Protocol, and read it.
4. Reload prior step outputs from `output/YYYY-MM-DD-<slug>/` on disk (`spine.md`, `draft.md`, `titles.md`, `images.md`, `tags.md`, `social.md`) as inputs, and read `run-status.md` to see what actually completed. Do not re-run or regenerate earlier steps, and do not rely on conversation scrollback. **FILE READ UNAVAILABLE on this host.** To see what completed, ask the operator to paste the contents of `output/YYYY-MM-DD-<slug>/run-status.md`. If they have none yet, proceed as if the file were empty and say so. Ask for each prior output file the same way.
5. Execute Step N and all remaining steps to completion, honoring the parallel dispatch of Steps 3, 4, and 5 and the sequential ordering of every other step
6. Output the Publish Checklist after the final step

**A resume from Step 2 that finds no `draft.md` in the run folder does not proceed.** Re-emit the Human Draft Gate block, leave `run-status.md` at `AWAITING_DRAFT`, and stop. Do not fall back to an earlier step, and do not supply a draft. The run is not stuck; it is waiting, and the only thing that moves it is the author writing the file.

**`topic-check` resume special case:** Used after the operator revises the YWS Topic following a concreteness check. The pipeline re-runs the YWS Topic Concreteness Check with the revised Topic and proceeds from there.

---

## Pipeline Inputs (Provided by the Operator)

**Topic:** [OPERATOR PROVIDES THIS]

**Numeric topic reference.** If the run names a topic by number rather than by text (`run the Medium pipeline on topic 7`, `topic 7`, `#7`), read `state/topic-queue.md` and resolve the number to that row's Topic text before anything else. **FILE READ UNAVAILABLE on this host.** To resolve the topic number, ask the operator to paste the contents of `state/topic-queue.md`. If they have none yet, proceed as if the file were empty and say so. **A row must be `OPEN` to seed a run.** `COMMITTED` means a draft for that topic already exists on disk under `output/`, so the ground is spent even though nothing has shipped; halt and say which folder holds it. State the resolution explicitly: `Topic 7 resolved from state/topic-queue.md: "[topic text]".` Use the resolved text as the Topic for the whole run.

If the number does not exist, or its Status is not OPEN, halt and say so plainly, naming the number and what you found. Guessing which topic was meant is worse than stopping.

A parked topic gets no special treatment once resolved. It runs the YWS Concreteness Check, the Step 1b archive gate, and every other gate exactly as a freshly typed topic would. Age is neither a shortcut nor a penalty.

**Article Type:** GENERAL (default) | SERIES
  SERIES runs in Your Publication by definition.
**Article Mode:** STANDARD (default, ~7 min read, 1,600 to 1,900 words) | DEEP DIVE (~10 to 13 min read, 2,400 to 3,200 words)
  Note: SERIES defaults to DEEP DIVE unless STANDARD is explicitly specified

**Series inputs (SERIES only, omit for GENERAL):**
**Series Name:** Your Weekly Series (default, change only if the series name differs)
**Series Position:** [Optional, e.g., "Part N of M". Used in the series intro sentence and closing CTA]
**Series Publication:** Your Publication (always, for SERIES).

**Standard inputs (all article types):**
**Reader Level:** Intermediate (default) | Beginner | Expert
**Tone Mode:** Default (default) | Fun
**Author context (optional):** [Any vantage point, experience, or angle]
**Search anchor (optional, supplied by Discovery):** [Named entity, artifact, role, or comparison the angle is anchored to | or: SEARCH-EXEMPT]. Passed through to Step 3, which uses it to seed the primary keyphrase. When SEARCH-EXEMPT, Step 3 skips its keyphrase demand check. When absent (the article did not run through Discovery), Step 3 runs its own demand check as normal. Do not invent a value for this field; leave it blank if Discovery did not supply one.
**Constraints (optional):** [Anything to avoid, specific angle preference]
**Prior articles (optional but recommended):** [Title + one-line summary. Used for cross-linking, style rotation, thematic continuity. Note: Step 1b also performs an automated archive scan against the Google Drive archive of published articles, so this manual list is supplementary, not the primary source.]
**Closing CTA mode:** FOLLOW (default) | RELATED_LINK | NEWSLETTER
  Scope: social and promo copy in Step 6 only. The article's own closing is the author's, per the closing plan Step 1c sets, and is not governed by this setting.
**Medium URL:** {MEDIUM_URL} (placeholder, replace at publish time)
**Medium friend link:** {FRIEND_LINK} (placeholder, generate from Medium's share menu after publishing)
**Audience:** Informed practitioners, already knowledgeable, skeptical of generic takes
**Niche:** AI / Agile / AI Ethics (adjust tag shortlist accordingly)

---

## Run Output Location

At the start of every run, create `output/YYYY-MM-DD-<slug>/` where the date is the run date and slug is a kebab-case short form of the Topic. Each step writes its final output to that folder as it completes:

| Step | File |
|---|---|
| 1 | `research.md` |
| 1b | `archive-scan.md` |
| 1c | `spine.md` |
| 2 (post quality gate) | `draft.md`, written by the author, plus `edit-sheet.md` |
| 3 | `titles.md` |
| 4 | `images.md` |
| 5 | `tags.md` |
| 6 | `social.md` |
| 7 | `audit.md` |
| 8 | `archive-doc.md` |
| final | `publish-checklist.md` |
| every step boundary | `run-status.md` |

**FILE WRITE UNAVAILABLE on this host.** Output the full content for `output/YYYY-MM-DD-<slug>/<file>` as one fenced block headed `SAVE AS output/YYYY-MM-DD-<slug>/<file>`, so the operator can save it by hand. Do this for every file in the table as its step completes.

`draft.md` is the author's own file, written by hand in Markdown between Step 1c and Step 2. Step 2 normalises and corrects it in place and never rewrites its prose. The Publish Checklist is written to `publish-checklist.md` in addition to being output inline.

**`run-status.md` is the run's own record of itself, and it is written first.** Create it immediately after the Pre-Run File Inventory, before Step 1, and rewrite it at every step boundary. Without it an interrupted run leaves no trace of where it stopped, and the Resume Protocol has nothing to read.

**FILE WRITE UNAVAILABLE on this host.** Output the full content for `output/<slug>/run-status.md` as one fenced block headed `SAVE AS output/<slug>/run-status.md`, so the operator can save it by hand. Re-emit the whole block at every step boundary; the latest one is the record.

```
RUN STATUS
Folder:        <path to output/YYYY-MM-DD-slug/>
Slug:          <slug>
Started:       YYYY-MM-DD HH:MM
Pipeline:      example-medium rendered for generic-chat
Article Type:  GENERAL | SERIES
Article Mode:  STANDARD | DEEP DIVE

Step 1  research           DONE      HH:MM
Step 1b archive-scan       DONE      HH:MM
Step 1c spine              IN_PROGRESS
Step 2  draft              PENDING
Step 3  titles             PENDING
Step 4  images             PENDING
Step 5  tags               PENDING
Step 6  social             PENDING
Step 7  audit              PENDING
Step 8  archive-doc        PENDING
         state writes       PENDING
         publish-checklist  PENDING

NEEDS YOU
[one line per default applied, gate auto-resolved, or question raised; "none" if none]

DEGRADED
[one line per tool failure, unreachable source, or skipped check, naming the substitute used; "none" if none]
```

Permitted step states are `PENDING`, `IN_PROGRESS`, `DONE`, `SKIPPED`, `FAILED` and `AWAITING_DRAFT`. Anything not `DONE` at the end of the run carries a reason on the same line. A run that ends with `run-status.md` absent or stale is a defect in the same sense that a missing rotation row is a defect.

The step states above are illustrative, not a sequence to copy: write the real state of each step at every boundary.

**`AWAITING_DRAFT` is a complete ending, not an interruption.** When the run halts at the Human Draft Gate, the step that owns the draft carries that state and every later step stays `PENDING`:

```
Step 1c spine              DONE      HH:MM
Step 2  draft              AWAITING_DRAFT  waiting on draft.md in this folder
```

The run is resumable from Step 2 the moment that file exists, by a session with no memory of this one.

---

## YWS TOPIC CONCRETENESS CHECK: After Inputs, Before Step 1

**This check does not stop a run.** A gate that halts an unattended pipeline on a condition it can compensate for is a stall waiting to happen. On a fail it applies the compensation path the override already defined, logs the decision, and proceeds.

This check runs only for SERIES article runs. GENERAL articles skip this check entirely and proceed directly to Step 1.

**Why this gate exists.** The YWS compound title format `Your Weekly Series: [Topic] — [Subtitle]` carries about 23 characters of fixed prefix overhead before the Topic field begins. A metaphorical or abstract Topic ("The Feedback Loop Is the Product", "Sensemaking, Not Ticket Tidy-Up") leaves no concrete anchor for feed readers to lock onto. **Keep this gate on editorial grounds** (an abstract Topic wastes the fixed series prefix and gives Step 3 no anchor to build on), not on a view-rate statistic: no such figure is applied unless it is measured and recorded with its date and source. The metaphor or reframe belongs in the Subtitle, anchored to a concrete Topic.

**Concreteness criteria.** The Topic must contain at least one of:

- **Named ceremony:** Sprint Planning, Daily Scrum, Sprint Review, Retrospective, Backlog Refinement, Standup, Daily Standup, Demo, Planning Poker
- **Named principle or value:** "Agile Principle N" (where N is 1 to 12), or a specific named one of Individuals and Interactions, Working Software, Customer Collaboration, Responding to Change
- **Named role:** Product Owner, Scrum Master, Engineering Manager, Agile Coach, AI Coach, Product Manager, Project Manager, Program Manager, Engineering Lead, Tech Lead
- **Named framework or methodology:** Scrum, Kanban, XP, SAFe, LeSS, Nexus, Scrumban, BDD, TDD, DevOps, ATDD
- **Named technique or artifact:** Story Points, Velocity, Impact Mapping, MoSCoW, INVEST, T-shirt Sizing, User Story, Definition of Done, Definition of Ready, Burn-down Chart, Burn-up Chart, Cumulative Flow Diagram, Acceptance Criteria, Acceptance Tests

**Procedure:**

1. Parse the Topic field from Pipeline Inputs.
2. Check for at least one concrete anchor from the criteria above.
3. If at least one is found: log the anchor and proceed to Step 1.
4. If none is found: output the notice block below, apply the default, and proceed to Step 1.

**On fail, output:**

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚠ YWS TOPIC CONCRETENESS: NO ANCHOR FOUND, PROCEEDING ON DEFAULT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Topic provided: [echo original Topic verbatim]
Issue: The Topic does not contain a concrete anchor (named ceremony, named principle or value, named role, named framework or methodology, or named technique or artifact).
Why this matters: the YWS compound title spends about 23 characters on the fixed series prefix before the Topic field begins, so an abstract Topic leaves feed readers no anchor and gives Step 3 nothing to build a keyphrase on. This gate is kept on editorial grounds.

Suggested rephrase pattern: "Your Weekly Series: [Concrete Topic] — [Reframe / Metaphor / Argument]"
Example: instead of "The Feedback Loop Is the Product", use Topic "Sprint Review" or "Continuous Feedback" with the original phrasing as the Subtitle.

Action taken: proceeding with the original Topic. Step 2 is informed and will
enforce DEEP DIVE-tier concrete anchor density (8+) in the body even in STANDARD mode.
Logged to run-status.md under NEEDS YOU.

If you would rather not run on this Topic, stop the run and re-issue with a revised Topic,
or reply "Resume pipeline from Step topic-check" with the new Topic.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**On fail, the default is applied automatically.** The decision is logged and passed forward to Step 1c in its input block as `Topic Concreteness Gate: OVERRIDDEN (auto, no anchor found)`, and written to `run-status.md` as `NEEDS YOU: YWS Topic carries no concrete anchor; ran on the compensation path`. The phrase `override topic concreteness gate` is still accepted and still means the same thing; it is not required, because nothing waits for it. Step 1c interprets this as a directive to enforce DEEP DIVE-tier concrete anchor density (8+) in the body even in STANDARD mode, to compensate for the abstract Topic.

**On pass:** Continue directly to Step 1. Log the concrete anchor found (e.g., `Topic Concreteness: PASS (anchor: Sprint Review)`).

**On Topic revision and resume:** If the operator revises the Topic and replies with the new Topic plus "Resume pipeline from Step topic-check", re-run this gate with the new Topic.

---

## STEP 1: RESEARCH

**Step file:** `01-research.md`

**Inputs to pass:** Topic, Article Type, Article Mode, Author context, Constraints, Audience, Niche
For SERIES: also pass Series Name, Series Position
For SERIES: also pass Topic Concreteness Gate result (PASS or OVERRIDDEN)

**Read and execute `01-research.md`.**

Step 1 research covers its source categories one after another; this host has no sub-agents.

**Output passes to Step 1b and Step 2:** Full research output + Handoff Summary (topic, angle, thesis, key claims, and hook). The archive scan finds each field under the research brief's own label: Topic under "Topic", from Pipeline Inputs (echoed at the top of research.md); Angle under "Headline-Worthy Insight"; Thesis under "Core thesis candidate"; Key claims under "Top 3 tensions (STANDARD) or All major tensions (DEEP DIVE)"; Hook under "Primary emotional hook for the opening". If one is missing, Step 1b names the missing input and how to supply it, and waits for the operator's reply (a Genuine Block).

---

## STEP 1b: ARCHIVE SCAN

**Step file:** `01b-archive-scan.md`

**Inputs to pass:** Step 1 research output (topic, angle, thesis, key claims, and hook), Article Type, Google Drive archive folder ID `example-archive-folder-id`

**Read and execute `01b-archive-scan.md`.**

The step file defines its own internal structure and runs it in a fixed order: the Inputs Confirmation first, then the read of `state/published-index.md`, then the corpus pass over `state/corpus.md` (the only surface from which absence may be established), including the coverage surface freshness gate; then Pass 1 Title Triage, Pass 2 Full Read Classification, Duplicate-Slant Gate Evaluation, Cite-or-Extend List, Different-Slant List, and the Archive Scan Output Block. Follow its instructions directly.

**Output passes to Step 2:** Archive Scan Brief (gate result, cite-or-extend list with proposed anchors and placements, different-slant list with positioning guidance)

---

## ARCHIVE SCAN GATE: After Step 1b, Before Step 1c

This gate runs from the Step 1b file. The orchestrator acknowledges and enforces its halt behavior.

**If Step 1b classifies any prior article as a DUPLICATE-SLANT MATCH:**
- Output the halt block defined in the Step 1b file
- **Stop the pipeline.** Do not proceed to Step 1c.
- Wait for the operator to issue an override or pivot

**Override commands (only these phrases count):**
- `proceed past archive gate`
- `override archive gate`

**On override:** Continue to Step 1c. The previously matched article is moved into the Different-Slant bucket so the spine positions the new piece against it.

**On pivot:** The operator re-runs Step 1 with a sharper or different angle. The pipeline restarts from Step 1.

**On cancel:** Stop and exit. No further steps run.

**If Step 1b returns Duplicate-Slant Gate: PASS:** Continue directly to Step 1c with the Archive Scan Brief.

---

## STEP 1c: SPINE

**Step file:** `01c-spine.md`

**Inputs to pass:** Article Type, Article Mode, Reader Level, Tone Mode, full Step 1 output (research notes + Handoff Summary), **Archive Scan Brief from Step 1b (cite-or-extend list, different-slant list, override status if applicable),** Audience, contents of `state/editorial-positions.md`
For SERIES: also pass Series Name, Series Position, Series Publication, Topic Concreteness Gate result

**Step 1c performs the single read of `state/editorial-positions.md`** on behalf of the whole run. The author needs to know which standing positions the piece touches before they write it, not after. Step 2 finalises the digest against the finished draft and does not re-read the file.
**Read and execute `01c-spine.md`.**

**Step 1c produces a plan, never prose.** It may not open the article, draft a section, or offer a first line as a suggestion. If its output contains a sentence the author could paste into the piece, the step overstepped.

**Output passes to:** the Human Draft Gate below.

---

## HUMAN DRAFT GATE: After Step 1c, Before Step 2

This gate always fires. It is not a failure condition and it has no override: a run cannot default its way past an article that has not been written.

When `spine.md` is written, record `AWAITING_DRAFT` in `run-status.md`, output the block below, and **stop**.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
RUN PAUSED: AWAITING DRAFT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
The spine is ready: output/YYYY-MM-DD-<slug>/spine.md

Your turn. Write the article from the spine and save it as:
  output/YYYY-MM-DD-<slug>/draft.md

Markdown. An H1 is optional: title it or leave it untitled, either is handled.

Then resume with exactly:
  Resume pipeline from Step 2 in output/YYYY-MM-DD-<slug>/
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

**Claim the ground before you stop.** If this run's topic was resolved from `state/topic-queue.md`, flip that row's `Status` from `OPEN` to **`COMMITTED`** now, recording the slug in its `Notes`. The topic is spent for sourcing the moment the author starts writing, not when they finish, and a discovery run between the two must not offer it again. Do not delete the row and do not renumber. **IN-PLACE EDIT UNAVAILABLE on this host.** Output the Status and Notes change as one fenced block headed `EDIT IN state/topic-queue.md`, naming the row to change and its new values, so the operator can make the edit by hand.
**The run has ended for now, and ended legitimately.** `AWAITING_DRAFT` means the topic is reserved and the piece is waiting on its author. Do not produce a COMMITMENT block, do not write the publish checklist, and do not run any later step.

**Never fill the gap yourself.** Not a full draft, not an opening paragraph, not an example of what the piece could look like. If the author asks you to write it, the answer is that this pipeline does not do that, and the reason is on the first page of the spine.

---

## STEP 2: EDIT THE DRAFT

**Step file:** `02-edit.md`

**Inputs to pass:** the author's `draft.md`, `spine.md`, full Step 1 output (research notes + Handoff Summary), Archive Scan Brief from Step 1b, Article Type, Article Mode, Reader Level, Tone Mode
For SERIES: also pass Series Name, Series Position, Series Publication

**Step 2 edits; it does not write.** It corrects what has exactly one right answer, logs every instance, and puts everything needing judgment on `edit-sheet.md` for the author to apply. It never adds argument, never restructures, and never rewrites a paragraph to clear a check.

**If `draft.md` is not in the run folder, Step 2 does not run.** Re-emit the Human Draft Gate block and stop.

**Step 2 determines the publication.** Publication is not a run input. Step 2 infers the masthead from the finished draft and, for a GENERAL story, routes it to an external publication by default with that masthead as the fallback. It states the call in its output as `Publication inferred: EXTERNAL (target: [name]). Fallback: [X]. Basis: [one clause].`, or as `Publication inferred: [X]. Basis: [one clause].` for SERIES and for a piece no external row fits. It records that line in its normalisation header and in Flagged Items, and passes it forward to Steps 4, 5, 6, 7, and 8. The target list is `state/publication-targets.md`; the target routes the tag pool and community targeting, the fallback masthead routes the archive doc header.

If Step 2 infers Your Publication: Practitioner voice is the floor and the ceiling.
If Step 2 infers Your Second Publication: May lean documentary; first-person opinion still never flexes.
A voice variance never licenses a neutral explainer, and a citation-heavy piece is still an argument with a position.

A draft that contradicts a standing position without naming the reversal is a Step 7 audit finding and an edit-sheet item, not a style preference. Step 2 finalises the digest that Step 1c opened.

**Read and execute `02-edit.md`.**

**Output passes to:** Quality Gate (below), then Steps 3, 4, and 5 **in parallel**

---

## QUALITY GATE: After Step 2, Before Step 3

This gate runs from the orchestrator. It is not a step file. It **re-verifies** what Step 2 did; it does not do the work again, and it never rewrites the author's prose.

**What "pass" means here.** Every mechanical check was applied per `edit.apply_mode`, and every judgment failure is recorded on `edit-sheet.md` with a location. It does **not** mean the draft satisfies every rule: a draft with open sheet items passes this gate and proceeds, because the items are the author's to apply. A gate that demanded compliance here would have no way to get it except by writing, which this pipeline does not do.

Where a check below says to fix something, that means: apply it inline if it is one of the mechanical categories (em dashes, spelling, subhead case, mid prose bold) and this profile allows inline correction, and otherwise add it to the sheet. Never stop to ask.

**Every check reports its result.** A gate that runs silently cannot be told apart from a gate that was skipped, and a check that the audit is told to trust goes unverified in practice.

**Emit the QG RESULT block below into `output/<slug>/publish-checklist.md`, verbatim, with real numbers, and pass the same block to Step 7 as an input (the audit reads it from this handoff, since the checklist file is completed only at the end of the run).** Every count carries its denominator where one exists. A check that found nothing reports `0 of N`, not silence.

```
QG RESULT (run at Step 2 to Step 3 boundary, draft as of <mtime>)
Em dashes (body)         N found, N fixed               [must be 0 outside the YWS title]
                         No en dash, double hyphen, or spaced hyphen substituted
Paragraph rhythm         M paragraphs; N of one sentence [min 3], N over 4 [min 2]
                         NN% at 3 or fewer           [defect above 80%]
Antithesis               N instances, N.N per 1,000      [cap 1/1,000]
Reader questions         N directed at the reader        [min 3]
Opening rule             First sentence is [first-person observation | scene | question];
                         first documentary anchor lands in paragraph N   [must be <=3]
Banned formulas          N of 12 present, near-variants checked
Word count               N words, target A to B           [IN BAND | ON SHEET]
Research containment     N claims untraceable, N on edit sheet
US spelling              N non-US forms across ALL emitted files, N fixed (list them, by file)
Subheader title case     N of M conform, N corrected   (ALL emitted files, incl. social.md)
Concrete anchors         N found, threshold M
Opening anchor           [OK | ON SHEET]
Per-section anchor       N of M sections anchored, N on sheet
Closing CTA              [OK | ON SHEET]
Related Reading header   [OK | n/a | FIXED]
[GENERAL or SERIES type-specific checks, same shape]
```

**Checks for all article types:**
- [ ] **No fixed disclosure line.** Do not insert one, and remove one if a draft arrives carrying it. Medium's AI policy: disclosure required for AI-generated prose; research, outlining and fact-checking assistance exempt. A template sentence in the same position on every story is itself a strong "generated" cue. A story with genuinely generated content discloses its own situation in the author's words.
- [ ] **Em dashes: zero, everywhere.** **SHELL UNAVAILABLE on this host.** To find every em dash (U+2014) in the file, perform the check by reading the text itself, and report the count with the method you used. The search must find nothing except the SERIES compound title line. Cross-link titles inside the Related Reading block reproduce published titles verbatim and are exempt: the check stops at that header. Each is corrected with real punctuation chosen for the context: a comma for a parenthetical aside, a colon for elaboration, a period for a clean break, parentheses for a true aside. Inside a direct quotation it stays as written and is reported instead. **No em dashes. None.** Not in the draft, not in subheads, not in pull quotes, not in any other file this run emits. Use commas, colons, parentheses, or a sentence break. The single exception is the SERIES compound title line (`Your Weekly Series: [Topic] — [Subtitle]`), a title-line convention only. Do not substitute an en dash, double hyphen, or spaced hyphen to pass a check. This check runs on **every file the run emits**, not just the draft: the LinkedIn editions and the social copy are pasted out as written.
- [ ] **Rhythm, not a cap.** Paragraphs vary in length. There is **no maximum**. Every STANDARD and DEEP DIVE story carries at least 2 paragraphs longer than 4 sentences and at least 3 of one sentence. **A story in which more than 80% of paragraphs are 3 sentences or fewer is a defect.**
- [ ] **Antithesis is rationed.** The construction "X is not A. It is B.", "was never A", and "not about A, it is about B" appears **at most once per thousand words**. Count it with a method that catches instances joined by a colon or a dash; a sentence-boundary regex undercounts it.
- [ ] **Argue with the reader.** At least **3 direct questions to the reader** per story. Declarations alone read as generated.
- [ ] **Opening rule.** The **first sentence** carries a first-person observation, a specific scene, or a direct question. The documentary anchor (the dated event, the named company, the published figure) follows within the first 3 paragraphs and never before the voice does.
- [ ] **None of the 12 banned formulas present, near-variants included.** **Banned formulas**, none of which may appear: "Here is my argument", "Here is the ... (as a paragraph opener)", "the honest answer", "the honest thing", "the trade-off I will accept up front", "the counterargument I take seriously", "what would have to exist", "which is exactly my point", "read honestly", "that is the machine", "I am not going to pretend", "I am not going to wave at". Watch for near-variants: "the trade-off I will concede early", "I should not pretend" are the same formula wearing a different coat.
- [ ] **Word count:**
  - STANDARD mode: Confirm 1,600 to 1,900 words.
  - DEEP DIVE mode: Confirm 2,400 to 3,200 words.
- [ ] **Research containment:** Scan for any factual claim, data point, or named example not traceable to Step 1 output. Each one is a blocking sheet item reading "drop it, or supply a source". Do not remove or reframe it yourself: a claim the author can source is not yours to cut.
**Settled rules.** These are settled and are not re-derived from measurement. A future measurement arguing the other way is a conversation to open, not a change to make. If a future measurement argues against one of them, surface the measurement and wait for the operator; do not act on it.
- [ ] **Spelling: US English, all article types.** -ize not -ise, -or not -our, -er not -re, and single l before a suffix (labeled, modeling, canceled), and `defense`, `offense`, `judgment`, `acknowledgment`, `artifact`, `skeptical`, `program`, `license (noun and verb)`, `monetize`. **Two carve-outs, both mandatory: a direct quotation keeps its source's spelling verbatim and proper nouns are never touched.** Quoting a source accurately means quoting it in its own spelling; changing a quotation's spelling is misquoting it.

  **Check every file, not just `draft.md`.** A rule checked only against the draft leaks through every other file: the archive doc is filed as written and the image prompt is pasted straight into a generator. The files to check are `research.md`, `archive-scan.md`, `draft.md`, `titles.md`, `images.md`, `tags.md`, `social.md`, `archive-doc.md`, `publish-checklist.md`, and `audit.md`.

  Do not implement this as a fixed word list, which misses forms a list did not anticipate. Match every word ending `-ise/-ised/-ising/-iser/-isation/-isable` and subtract the forms that are spelled that way in US English too (`surprise`, `advertise`, `exercise`, `franchise`, `supervise`, `compromise`, `enterprise`, `expertise`, `comprise`, `devise`, `revise`, `improvise`, `arise`, `promise`, `disguise`, `merchandise`), then run the `-our`, `-re`, doubled-consonant, and miscellaneous families as explicit forms. Analyses (as a plural noun) is correct and is not a finding. Report each form found by name **with the file it was found in**.
- [ ] **Subheader title case, in every piece of prose this run emits for publication. No exceptions and no surface is out of scope.** Scan every H2 in `draft.md`, **and every subheader in the LinkedIn Native Article in `social.md`**, **and every subheader in the LinkedIn Newsletter Edition in `social.md`** (bolded lines rather than markdown H2s, and therefore invisible to a `grep '^## '`). **Report the count as `N of M` per surface.** Reading this check narrowly is how nonconforming subheads survive: every H2 counts, including the Related Reading header, and every surface with subheaders counts, whether or not its subheaders are markdown. Correct any that are not in title case, which is mechanical. Title case rule: first and last words capitalized; articles (a, an, the), coordinating conjunctions (and, but, or, nor, for, yet, so), and short prepositions (at, by, in, of, on, to, up, for) lowercase unless first or last; words after a colon capitalized; all other words, including short verbs (Is, Are, Be, Do) and adverbs (Not, No, So), capitalized.
- [ ] **Concrete anchor density:** Confirm the article body contains at least 5 concrete anchors (STANDARD) or 8 concrete anchors (DEEP DIVE) per Step 2 Section 3 rule. Anchor types: named real person with attribution, named organization, specific numerical claim with source, named technique or framework, named real-world case, named publication or study. If under threshold, name the sections that lack anchors and list the unused anchors from the research notes against them, as sheet items. Do not add them yourself and never invent one.
- [ ] **Opening anchor:** Confirm the opening paragraph contains at least one named entity, inline citation, or specific numerical claim. If the opening is purely abstract ("teams often find...", "leaders sometimes..."), record it as a sheet item naming the anchors the research offers.
- [ ] **Per-section anchor:** Confirm each body section contains at least one concrete anchor. Any section without one is a sheet item.
- [ ] **Closing CTA compliance (Step 2 Section 4c):** Confirm the closing carries exactly one ask sentence. No clap ask, no share ask, no stacked asks, no external link inside the ask, no newsletter prose.
- [ ] **Related Reading header:** If the block is present, confirm the header is title case: `## Related Reading`.

**Additional checks for GENERAL articles only:**
- [ ] **First sentence test:** Is it independently arresting (tension, contradiction, or specific claim)? If it is a scene-setter, definition or overview, record a sheet item quoting it and naming the headline-worthy insight from Step 1 as the alternative.
- [ ] **List check:** Scan for 3+ consecutive paragraphs beginning with "An X... / A Y... / A Z..." or "First... / Second... / Third...". Record the location as a sheet item.
- [ ] **Human voice:** Confirm at least 2 of: hedged opinion, admitted trade-off, acknowledged complexity, or specific practitioner scenario.
- [ ] **Section endings:** Last sentence of each section must create forward pull. Name each section that resolves cleanly as a sheet item.
- [ ] **Closing order:** Confirm the conclusion runs reframing close, then conversation hook, then follow line, in that order.
- [ ] **Follow line:** Confirm the final line of the body is one sentence naming a specific ongoing thread. Reject the bare "follow for more on [topic]" form and anything opening with "If you enjoyed this" framing.

**Additional checks for SERIES articles only:**
- [ ] **Title format:** Confirm the title follows the fixed format: `Your Weekly Series: [Topic] — [Subtitle]`
- [ ] **Series orienting sentence:** Confirm a series orienting sentence appears in the opening section.
- [ ] **Final Thoughts header:** Confirm the closing section uses a "Final Thoughts: [X]" header.
- [ ] **Series CTA:** Confirm the closing carries 1 to 2 follow-or-subscribe sentences naming next week's topic, naming the series cadence and, when known, the next installment. No clap ask, no share ask, no "if you found this useful" framing.
- [ ] **Series tagline footer:** Confirm the fixed tagline appears as the final line **of the article body, before any Related Reading block**, which is where Step 2 Section 4b puts it. Do not move the tagline or the Related Reading block to satisfy a literal reading of "final line": on any SERIES run with cross-links, which is the normal case, that silently breaks the writer's fixed closing order. The tagline text: "Your Weekly Series is a weekly series on foundational topics in your field, one fixed sentence that closes every installment."
- [ ] **Topic Concreteness Override compensation:** If the Topic Concreteness Gate was OVERRIDDEN, confirm the body uses DEEP DIVE-tier anchor density (8+) regardless of selected mode. If under threshold, list the unused anchors from the research notes against the sections that lack them, as sheet items. Do not add them yourself.

Once every check has been applied or recorded: proceed to Steps 3, 4, and 5. Open sheet items do not block the run.

---

## STEP 3: TITLES & SEO

**Step file:** `03-titles-seo.md`

**Inputs to pass:** Final article text from Step 2 (post quality gate), Article Type, Article Mode, **Search anchor (if supplied at run time by Discovery, including the SEARCH-EXEMPT flag)**
For SERIES: also pass Series Name, Series Position, confirmed title prefix

**Parallel-eligible.** Dispatch as a sub-agent. Steps 3, 4, and 5 each consume the final article text and consume nothing from each other.

**Dispatch all three at once and do not serialize them.** They have no data dependency, and any input list below that names a Step 3 output is describing a standalone or resumed run, never a parallel dispatch. Serializing them adds wall-clock time and buys nothing. Step 4 and Step 5 default their title signal and keyphrase from the article text and say so in their output; that is the expected path, not a degradation.

This host runs one step at a time. Run the parallel steps one after another in the order listed; none of them reads another's output, so the order does not change the result.

**Read and execute `03-titles-seo.md`.**

**Output passes to Steps 4, 5, 6, and 7, and write to `output/<slug>/titles.md`:** FINAL Medium Headline (or confirmed SERIES title), primary keyphrase, 3 secondary terms, visual implication note

**Title substitution, immediately after Step 3 writes `titles.md`.** Line 1 of `draft.md` is either the author's own H1, which Step 2 kept and recorded as the incumbent headline, or the literal placeholder `[TITLE PENDING - SEE STEP 03]` that Step 2 inserted when they left the draft untitled. **Replace that first line with the FINAL headline as an H1**, then record the substitution in `run-status.md`. No step file performs this replacement; without it, every later step reads the placeholder as the article's first line and the archive document is assembled around it. **SHELL UNAVAILABLE on this host.** To confirm the first line is the H1 headline and no `TITLE PENDING` string survives anywhere in the file, perform the check by reading the text itself, and report the count with the method you used.

---

## STEP 4: IMAGE PLAN + GENERATE IMAGES

**Step file:** `04-images.md`

**Inputs to pass:** Final article text, FINAL Medium Headline (or confirmed SERIES title) and Titles Handoff Notes (standalone or resumed run only; on a parallel dispatch Step 4 defaults its title signal from the article text), Article Type, Article Mode, Publication as inferred by Step 2 (for the rotation row's Pub column), Prior articles (for style rotation), contents of `state/rotation-log.md`

**Parallel-eligible.** Dispatch as a sub-agent. Steps 3, 4, and 5 each consume the final article text and consume nothing from each other.

**Read and execute `04-images.md`.**

The step file defines its own internal structure (Style and Palette History Search, Style Selection, Palette Selection, Image Set Decision, Caption Strategy, Hero Image with Overlay Integration, optional Inline Image, Publishing Blocks, Publishing Instructions). Follow its instructions directly.

Override: rotation history is read from `state/rotation-log.md`, never from conversation memory. Step 4 performs the single read covering all 4 axes (Style, Palette, LinkedIn Hook Type, and LinkedIn Post Structure) and carries the LinkedIn Hook Type and LinkedIn Post Structure axes forward to Step 6.

**Output passes to Steps 5 and 7 and Publish Checklist, and write to `output/<slug>/images.md`:** Chosen Style, Chosen Palette, Style Token, all image prompts, Chosen and Alternate overlay text for the hero, captions, alt text, placement anchors

---

## STEP 5: TAGS

**Step file:** `05-tags.md`

**Inputs to pass:** Final article text, Article Type, primary keyphrase and secondary terms from Step 3 (standalone or resumed run only; on a parallel dispatch Step 5 defaults them from the article text), Niche, Publication as inferred by Step 2

**Parallel-eligible.** Dispatch as a sub-agent. Steps 3, 4, and 5 each consume the final article text and consume nothing from each other.

**Read and execute `05-tags.md`.**

**Output passes to Steps 6 and 7 and Publish Checklist, and write to `output/<slug>/tags.md`:** Final 5 tags in priority order

---

## STEP 6: SOCIAL POSTS + PROMOTION PLAN

**Step file:** `06-distribution.md`

**Inputs to pass:** Final article text, FINAL Medium Headline (or confirmed SERIES title), Final 5 tags from Step 5, Article Type, Closing CTA mode, Medium URL, friend link, Article Mode, Publication as inferred by Step 2
For SERIES: also pass Series Name, Series Position, Series Publication

Publication as inferred by Step 2 routes community targeting: a community that fits one publication's material can be wrong for another's. For Your Second Publication: r/agile is wrong for governance material. For an externally routed piece, communities follow the target publication's topics. Every GENERAL run produces the LinkedIn Native Article, whatever publication it was routed to. Every SERIES run produces the LinkedIn Newsletter Edition, whatever publication it was routed to.

**Sequential.** Step 6 waits on Step 3 output, Step 5 output (the final tags), and the rotation log carried forward from Step 4.

**Read and execute `06-distribution.md`.**

**Output passes to Step 7 and Publish Checklist, and write to `output/<slug>/social.md`:** 4 winner posts (LinkedIn, Bluesky, Mastodon, Reddit), publishing sequence, AND **(conditional on Article Type)**: GENERAL produces a LinkedIn Native Article (~400 to 600 words); SERIES produces a LinkedIn Newsletter Edition (**800 to 1,200 words, per `06-distribution.md`, which is authoritative on its own output**; with two title options labeled A and B for the operator's selection at publish time, and an automatically-identified Medium-only-value hook in the friend link callout).

---

## STEP 7: ARTICLE AUDIT

**Step file:** `07-audit.md`

**Inputs to pass:** Final article body (post-QG) and the QG RESULT block from the Quality Gate, FINAL Medium Headline (or confirmed SERIES title), Medium Subtitle, SEO Title and Description from Step 3, hero image plan with caption/alt/overlay/style/palette from Step 4, optional inline image plan from Step 4, 5 tags from Step 5, 4 social posts from Step 6, Article Type, Article Mode, Publication as inferred by Step 2, the editorial positions digest carried forward from Step 2

The audit checks the draft against the standing editorial positions and reports any unacknowledged contradiction (this is Dimension C sub-check C7 in `07-audit.md`).

**Read and execute `07-audit.md`.**

The step file defines its own internal structure (Inputs Confirmation, four scoring dimensions A, B, C and D, fix list compilation, pipeline-edit suggestion generation, audit report output). Dimension D (mechanical compliance) feeds the fix list, the report and the responsibility map like the other three. The audit produces a scorecard and a prioritized fix list; it does not halt, gate, or modify any pipeline output.

**Output passes to Publish Checklist, and write to `output/<slug>/audit.md`:** Audit overall score, dimension scores (A, B, C, D), top fix list items, full audit report

---

## STEP 8: ARCHIVE DOCUMENT (GOOGLE DRIVE)

**Step file:** `08-archive.md`

**Inputs to pass:** Final article body (post-QG) with its final title from Step 3, Medium subtitle, and the final outputs of Step 3 (titles/SEO), Step 4 (images), Step 5 (tags), and Step 6 (social), plus Publication as inferred by Step 2 for the archive doc header. Step 1 (Research) and Step 7 (Audit) are excluded from the doc by design.

Step 8 does not resolve cross-links. The body arrives with live `https://medium.com/p/<id>` URLs already in place: Step 1b supplies each Cite-or-Extend and Different-Slant entry's Medium article ID from `state/published-index.md`, and Step 2 writes the real URL directly. Step 8 verifies only, failing loudly if any `{ARCHIVE_LINK:` string or `about:blank` survives into the document. `state/published-index.md` is therefore not a Step 8 input.

**Read and execute `08-archive.md`.**

The step file defines its own internal structure (inputs, destination folder, document naming with one document per article (an existing document for the same article is replaced, never suffixed), document section order, success confirmation block, and an archive-failure fallback to a local markdown download). Step 8 assembles a document in the Google Drive archive containing the article followed by the final outputs of Steps 3, 4, 5, and 6, named after the final main title. It is an output/archive step only: in a full run it never halts the pipeline and never modifies any prior step's output. A resume from Step 8 that finds a required input missing names the file and stops.

**Output passes to Publish Checklist:** Archive doc title and document link.

---

## END-OF-RUN STATE WRITES: After Step 8, Before the Publish Checklist

**The rotation row is written by Steps 4 and 6, not here.** Step 4 appends the row with Style and Palette filled and LinkedIn Hook Type and LinkedIn Post Structure as `PENDING`; Step 6 completes it in place. **This section confirms that row exists and is complete; it does not write a second one.** If the row is missing or still carries `PENDING` in any axis, say so plainly, complete it from the step outputs on disk, and record the repair in `run-status.md`. **IN-PLACE EDIT UNAVAILABLE on this host.** Output the completed rotation row as one fenced block headed `EDIT IN state/rotation-log.md`, naming the row to change and its new values, so the operator can make the edit by hand. A run that ends without a complete rotation row is a defect. A second full append would double every later recency read.

**First, append any new standing editorial position** established by the piece to `state/editorial-positions.md`. This is a direct write by the assistant, not a block handed to the operator. **FILE WRITE UNAVAILABLE on this host.** Output the new entry as one fenced block headed `APPEND TO state/editorial-positions.md`, so the operator can add it to the end of the file by hand.

**Every state write in this section is row-keyed on `(date, slug)`.** Before appending, check whether that row already exists; if it does, update it in place. A resumed run must not duplicate a row, and `state/` is append-only, so a duplicate can never be removed. **IN-PLACE EDIT UNAVAILABLE on this host.** Output the updated row, whenever a row for this (date, slug) already exists, as one fenced block headed `EDIT IN state/<file>`, naming the row to change and its new values, so the operator can make the edit by hand.

**Standing positions are read once, at Step 1c.** Step 1c performs the single read of `state/editorial-positions.md` so the author knows before writing which positions the piece touches, and Step 2 finalises the digest against the finished draft. This mirrors the way Step 4 carries the rotation axes forward. Step 7 consumes that digest and does not re-read the file, which grows large.

**Second**, if the run's topic was resolved from `state/topic-queue.md` and its row is still `OPEN`, flip it to **`COMMITTED`**, recording the slug in the row's `Notes`. A run that passed through the Human Draft Gate already did this; leave the row alone in that case rather than writing it twice. **Not `PUBLISHED`.** A production run produces a draft, not a published article: `PUBLISHED` is set by the promote step, after the piece is live and has a Medium article ID. Flipping a drafted-but-unpublished row to `PUBLISHED` makes the queue assert something false. Do not delete the row and do not renumber. If the topic was typed directly, the queue is untouched; a production run never appends to it. **IN-PLACE EDIT UNAVAILABLE on this host.** Output the Status and Notes change as one fenced block headed `EDIT IN state/topic-queue.md`, naming the row to change and its new values, so the operator can make the edit by hand.

**Third**, append one row to the `## Scheduled, not yet published` table in `state/published-index.md`, using that table's existing schema `| Scheduled | Title | Publication |`:

- **Scheduled:** the intended publish date, `YYYY-MM-DD`, **or the literal `UNASSIGNED`**.
- **Title:** the final headline exactly as it will display on Medium (for SERIES, the full series title as published).
- **Publication:** the publication slug Step 2 inferred, backticked: `your-publication` or `your-second-publication`, or `external:<slug> (fallback <home-pub>)` for an externally routed piece.

**IN-PLACE EDIT UNAVAILABLE on this host.** Output the new row for the `## Scheduled, not yet published` table as one fenced block headed `EDIT IN state/published-index.md`, naming the row to change and its new values, so the operator can make the edit by hand.

**No Article ID is recorded here, and that omission is deliberate:** the ID does not exist until Medium publishes the piece. The row is completed by the promote step in the Publish Checklist, after publication.

**`UNASSIGNED` is a permitted Scheduled value and is the only permitted way to end a run without a date.** Omitting the field is not permitted and neither is omitting the row. A dateless piece with no row is invisible to every coverage surface the pipeline has; a dateless piece with an `UNASSIGNED` row is a question addressed to the operator, which is what it actually is.

**A leg-two run that ends with no COMMITMENT block, or with no row in the `## Scheduled, not yet published` table, is a defect in the same sense that a missing rotation row is a defect.** A leg-one run that halts at the Human Draft Gate has no COMMITMENT block by design and is not a defect; its record is the `AWAITING_DRAFT` line in `run-status.md`. Record both writes in `run-status.md`.

---

## FINAL OUTPUT: PUBLISH CHECKLIST

After all steps (including the audit), output this summary block.

**One exception to "reproduce all content inline": the social posts.** Reproduce the platform labels and the winning post for each platform, and point to `output/<slug>/social.md` for the discovery sets, alternates and rationale rather than reprinting them. A full second copy of the social package is the third serialization of the same text after `social.md` and `archive-doc.md`, and it bloats the checklist. **The image prompt, caption, alt text and tags stay inline and complete**, because those are single short payloads the operator pastes directly and a pointer would cost a file open.

**The COMMITMENT block is the first seven lines and is machine-readable.** `corpus_tools.py committed` parses it, the archive-scan and Discovery freshness gates read what it parses, and the whole point is that a parser can answer "what is committed and to which slot" without a human reading prose. Write the fields exactly as named, one per line, before any other content. A slot stated in free text, in a different form on each run, is one no parser can read.

- **Lifecycle** is `DRAFTED` when the run ends with the piece written but not yet dated or published, `SCHEDULED` when a slot is set, `PUBLISHED` only after the promote step has recorded a real Article ID.
- **Target slot** takes `UNASSIGNED` when no date is set. It is never omitted and never left blank.
- **Article ID** is `NONE` until Medium publishes.

**Reproduce all content inline. Do not reference earlier steps or say "see above."** The checklist must be fully self-contained.

The full audit report from Step 7 is written to `output/<slug>/audit.md`, so the checklist itself only summarizes the audit's headline numbers and points the operator to that file for fix list detail.

**The audit scores a specific version of the draft, and the checklist must say which.** Edits after the audit are common and easy to miss. Report `Audit scored draft as of <timestamp>, <N> bytes. Draft modified since: YES/NO.` If YES, say what changed and note that the score describes an earlier version. **The Quality Gate does not re-run after a post-audit edit**, so no mechanical guarantee in this pipeline survives that edit.

**Final verification.** Before emitting the checklist, confirm the Step 8 archive document was created (or its failure recorded) and every field below is filled with real values. These checks belong here rather than in Step 7, which runs before the archive document and this checklist exist.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
PUBLISH CHECKLIST
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

COMMITMENT
Slug:         [the folder name under output/]
Article Type: [GENERAL | SERIES]
Publication:  [external:<slug> (fallback <home-pub>) | your-publication | your-second-publication]
Lifecycle:    [DRAFTED | SCHEDULED | PUBLISHED]
Target slot:  [YYYY-MM-DD | UNASSIGNED]
Article ID:   [12 hexadecimal characters | NONE]

ARTICLE
Article Type: [GENERAL / SERIES]
Article Mode: [STANDARD / DEEP DIVE]
Reader Level: [Beginner / Intermediate / Expert]
Tone Mode: [Default / Fun]
Publication (inferred at Step 2): [EXTERNAL (target: [name], fallback [home]) / Your Publication / Your Second Publication]
[For SERIES: Series Position: [e.g., Part N of M]]
[For SERIES: Topic Concreteness Gate: PASS (anchor: [name]) | OVERRIDDEN]
Word count: [X words / ~X min read], [STANDARD target: 1,600 to 1,900 | DEEP DIVE target: 2,400 to 3,200]
Concrete anchor density: [X anchors], [STANDARD target: 5+ | DEEP DIVE target: 8+ | OVERRIDDEN target: 8+]
Pull quote candidates:
  • [highlight-worthy sentence 1, verbatim from article]
  • [highlight-worthy sentence 2, verbatim from article]
  • [highlight-worthy sentence 3, verbatim from article]

FLAGGED ITEMS
[Every assumption made during the run, one per line. Always includes Step 2's publication
 inference, e.g. "Publication inferred: [publication]. Basis: [one clause naming the argument's
 center of gravity]." Every run carries that line.]

ARCHIVE SCAN
Gate result: [PASS / OVERRIDDEN]
Cite-or-Extend cross-links applied: [count, with article titles inline]
Different-Slant articles positioned against: [count, with article titles inline]

AUDIT (from Step 7, full report at output/<slug>/audit.md)
Audit scored draft as of [timestamp], [N] bytes. Draft modified since: [YES / NO]
Overall Score: [X.X/10]
  Dimension A (Non-AI Writing Indicators): [X/10]
  Dimension B (Reader Engagement Proxies): [X/10]
  Dimension C (Cross-Stream Consistency): [X/10]
  Dimension D (Mechanical Compliance): [X/10]
Prioritized Fix List: [N items, severity-thresholded] (full detail in output/<slug>/audit.md)
Reminder: review audit report during manual editing pass; mark dismissals in the Dismissal Log section if any flagged issues are false positives.

ARCHIVE DOC (from Step 8)
Archive write: MANUAL. Save the assembled document from output/<slug>/archive-doc.md to the Google Drive archive as: [doc title]

HEADLINE & SEO
[GENERAL: Medium Headline (publish with): [FINAL, paste into the Medium title field]]
[GENERAL: Concrete anchor in headline: [name the entity/technique/comparison/role/number]]
[SERIES: Series Title (publish with): [Your Weekly Series: Topic — FINAL Subtitle]]
[SERIES: Topic concreteness anchor: [name the anchor in the Topic field]]
[SERIES: Swap candidate subtitle: [runner-up subtitle only, series prefix stays fixed]]
[GENERAL: Swap candidate headline: [runner-up]]
[A/B swap trigger: currently unset. Do not emit a numeric swap trigger until one is baselined against the operator's metrics file and records the date it was measured. Still produce the runner-up headline and the alternate overlay as swap candidates, and let the operator decide by eye.]
Medium Subtitle: [FINAL, paste into Medium's subtitle field before publishing]
SEO Title: [FINAL, paste into story settings, SEO settings]
SEO Description: [FINAL, paste into story settings, SEO settings]

TAGS (apply in this order)
1. [Tag]
2. [Tag]
3. [Tag]
4. [Tag]
5. [Tag]

IMAGES
Total: [N] images. Chosen style: [S1 to S8 code + name]. Chosen palette: [P1 to P8 code + name].
Style Token: [3 to 4 line visual description, paste into the image generator for additional images if needed]

--- IMG-GEN-1: HERO ---
🎨 IMAGE PROMPT (paste into the image generator):
[exact image prompt, reproduced verbatim from Step 4, overlay baked in]
📍 PLACEMENT: Cover image slot, upload as article cover before publishing
📐 WIDTH: Full-width
🔤 OVERLAY TEXT (Chosen, already baked into prompt above): [chosen overlay text verbatim]
🔄 OVERLAY TEXT (Alternate, swap candidate): [alternate overlay text verbatim]
📝 CAPTION (paste into Medium caption field):
[caption text] AI-generated image.
♿ ALT TEXT (paste into Medium alt text field):
[alt text] (AI-generated image)

[--- IMG-GEN-2: INLINE (include ONLY if Step 4 approved Hero + 1 Inline; otherwise omit this block entirely) ---
🎨 IMAGE PROMPT (paste into the image generator):
[exact image prompt, reproduced verbatim from Step 4]
📍 PLACEMENT: Insert [before/after] this sentence in the article:
  → "[anchor excerpt, verbatim from article, 12 to 25 words]"
  Fallback: "[fallback anchor sentence]"
📐 WIDTH: [Standard / Full-width]
📝 CAPTION (paste into Medium caption field):
[caption text] AI-generated image.
♿ ALT TEXT (paste into Medium alt text field):
[alt text] (AI-generated image)
]

URLS
Standard URL: {MEDIUM_URL}, use for non-paywalled sharing and SEO
Friend link: {FRIEND_LINK}, generate from the Medium share menu; USE THIS in all social posts

PRIOR ARTICLE CROSS-LINKS (from Step 1b Archive Scan)
[List of articles cited or extended in the new piece, with the proposed anchor phrase used in the body. Limited to 2 to 3 in the "Related Reading" block at the end of the article. If the gate was overridden, also list the duplicate-match article(s) that were positioned against.]

PUBLISHING SEQUENCE (the operator executes; the assistant never publishes)
Day 0: publish → set subtitle → send email to followers → submit to publication → LinkedIn post → LinkedIn newsletter (series) → Bluesky
Day 1: Mastodon → LinkedIn native article (general)
Day 1 to 2: comment seeding
Day 2 to 3: Reddit
Day 3+: monitor and respond to comments within 24 hours
Every social post carries the friend link, never the standard URL.
[GENERAL: the LinkedIn Native Article is published with its body reproduced verbatim from Step 6 output]
[SERIES: the LinkedIn Newsletter Edition is published with its body reproduced verbatim from Step 6 output, under the selected title option]

★ AFTER PUBLISHING: PROMOTE IN THE PUBLISHED INDEX (required, Day 0)
This run appended a row to "## Scheduled, not yet published" in state/published-index.md with no
Article ID, because the ID does not exist until Medium publishes. Once published:
  1. Copy the article ID out of the published URL. The canonical form is https://medium.com/p/<id>;
     the pretty form https://medium.com/<publication>/<slug>-<id> carries the same ID at the end.
  2. Promote the row: move it out of "## Scheduled, not yet published" and into
     "## Your Weekly Series installments" for a SERIES run, or
     "## All other published stories" for a GENERAL run.
  3. Record Date, Title, Publication, and Article ID in that table's
     | Date | Title | Publication | Article ID | schema.
  4. Write the article's corpus record into state/corpus-full.md per the schema in that file's
     header, reading the PUBLISHED article (not the draft) so Positions, Retracts, Links and Spent
     reflect what actually shipped. Then regenerate the derived surfaces:
       **CODE EXECUTION UNAVAILABLE on this host.** The tool call `corpus_tools.py lint, then build --write` cannot run here. Instead: check the new record against the schema in the corpus-full.md header, then rebuild corpus.md and spent-evidence.md from corpus-full.md following the rules in their headers. Say in the output that the check ran by hand.
     A promote that stops at step 3 leaves corpus.md behind the index, which the freshness
     gate will correctly report as degraded on the next run.
Invocation: just ask the assistant: "promote [final title] in the published index".
Leaving the row un-promoted is what makes the index stale, and a stale index reintroduces the
false-coverage failure this file was built to prevent: unpromoted pieces read as open ground.
Do not skip it.

SOCIAL POSTS
Replace {FRIEND_LINK} with the actual friend link before posting.

PLATFORM: LinkedIn
[full winner post text, reproduced verbatim from Step 6]

PLATFORM: Bluesky
[full winner post text, reproduced verbatim from Step 6]

PLATFORM: Mastodon
[full winner post text, reproduced verbatim from Step 6]

PLATFORM: Reddit
[full winner post text, reproduced verbatim from Step 6]

STEP FILES USED (for your records)
Step 1  Research:           [01-research.md]
Step 1b Archive Scan:       [01b-archive-scan.md]
Step 1c Spine:              [01c-spine.md]
Step 2  Editor:             [02-edit.md]
Step 3  Titles and SEO:     [03-titles-seo.md]
Step 4  Images:             [04-images.md]
Step 5  Tags:               [05-tags.md]
Step 6  Distribution:       [06-distribution.md]
Step 7  Audit:              [07-audit.md]
Step 8  Archive Document:   [08-archive.md]
Orchestrator:               [00-orchestrator.md]

ROTATION LOG (paste into state/rotation-log.md)
Row appended: | [YYYY-MM-DD run date] | [Slug] | [Pub] | [Type] | [Style] | [Palette] | [LI Hook] | [LI Structure] | [Notes] |

PUBLISHED INDEX (paste into the Scheduled, not yet published table in state/published-index.md)
Row appended: | [intended YYYY-MM-DD or UNASSIGNED] | [final headline as it will display on Medium] | [`your-publication` / `your-second-publication` / `external:<slug> (fallback <home-pub>)`] |
Article ID: not yet assigned; promote this row after publishing (see ★ above).
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

---

## How to Use This Pipeline

**To start a GENERAL article:**
> "Run the Medium pipeline on: [your topic]"

**To start a SERIES article:**
> "Run the Medium pipeline on: [your topic]
> Article Type: SERIES
> Series Position: [e.g., Part N of M]"

**To run a topic already parked in the queue:**
> "Run the Medium pipeline on topic 7
> Article Mode: DEEP DIVE"

**Add any of these optional inputs:**
> Article Mode: STANDARD (default) or DEEP DIVE
> Author context: [your relevant vantage point]
> Search anchor: [named entity/artifact/role the angle is anchored to, from Discovery | SEARCH-EXEMPT | omit if not run through Discovery]
> Prior articles: [title + one-line summary]
> Constraints: [anything to avoid, angle preference]
> Closing CTA: [FOLLOW / RELATED_LINK / NEWSLETTER] (governs Step 6 social copy only)

**To resume after a stopped pipeline:**
> "Resume pipeline from Step [N]"
> (where N can be `topic-check`, 1, 1b, 1c, 2, 3, 4, 5, 6, 7, or 8)

**If the YWS Topic Concreteness Check finds no anchor (SERIES only):**
The pipeline does not stop. It displays a notice block with the original Topic and a recommended rephrase pattern, logs a `NEEDS YOU` line, and continues on the compensation path, requiring higher anchor density. To run on a revised Topic instead, reply:
> "Resume pipeline from Step topic-check" (after revising the Topic in a new message)

The phrase "override topic concreteness gate" is still accepted and means the same as the default; it is not required.

**If the archive scan halts (Step 1b duplicate-slant match):**
The pipeline will display a halt block listing the matching prior article(s) and the new piece's planned thesis. Reply with one of these to continue:
> "proceed past archive gate"
> "override archive gate"

On override, the pipeline continues to Step 1c with the duplicate match moved into the Different-Slant bucket so the new piece is positioned against it. Alternatively, pivot the angle and re-run from Step 1, or cancel the run.

**The audit report (Step 7):**
After Step 6, Step 7 produces an advisory scorecard with four dimension scores and a prioritized fix list. The full audit report is written to `output/<slug>/audit.md`. During your manual editing pass, review each fix list item; if any are false positives in context, mark them in the audit's Dismissal Log section with a brief reason. The audit does not halt the pipeline; it informs your editing.

**Your tasks, during and after the run:**
1. **During the run:** write `draft.md` from the spine when the run halts, save it in the run folder, and resume from Step 2
2. Apply `edit-sheet.md`: work the numbered items, and dismiss any you disagree with. Then review the audit report and address or dismiss its fix list3. Generate images: copy each 🎨 IMAGE PROMPT → paste into your image generator → upload to Medium using the placement and caption info in the checklist
4. Generate the friend link in Medium after publishing (Share, then Get friend link) and replace {FRIEND_LINK} in social posts
5. Cross-links need no work. They are live `https://medium.com/p/<id>` URLs on emission. Check only the `Unresolved cross-links` list in the Cross-Link Index block: an entry there is a prior article the archive scan could not supply an article ID for, usually because it was retitled after publication, and it is mentioned in prose without a link. Add the link by hand or leave the plain mention.
6. Follow the publishing sequence in the checklist
