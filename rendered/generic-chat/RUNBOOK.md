# Runbook: Example: analytical essays on Medium

This folder is a complete, self-contained content pipeline rendered for **Generic chat assistant (no tools)**. It is plain markdown: you run it by giving the files to your AI assistant. Nothing here runs by itself, and the assistant never publishes, posts or emails anything; it produces drafts and checklists, and you ship.

## What is in this folder

| Path | What it is |
|---|---|
| `production/` | 10 steps plus an orchestrator: topic to a publish-ready Medium article and its distribution package |
| `discovery/` | 6 steps plus an orchestrator: is a topic worth writing, and at what angle |
| `remediation/` | fixing and re-sharing an article that is already published |
| `state-template/` | empty state files; copy them to `state/` once (see `STATE-README.md`) |
| `tools/` | `corpus_tools.py` and its config; copy to `tools/` |
| `INVOCATION.md` | every phrase to paste, ready to copy |
| `SETUP-PROMPT.md` | an interview your assistant runs to build a profile of your own |

## Set up your working folder

1. Make a folder for your writing. Inside it, create `pipeline/` and copy `production/`, `discovery/`, `remediation/` into it.
2. Copy `state-template/*` into `state/`.
3. Copy `tools/` into `tools/`. It needs Python 3 and nothing else.
4. Your assistant cannot read files, so keep the folder open beside it: you will paste each step file when the orchestrator asks for it.

## What your assistant does, and what you do

The assistant has no tools on this host. Every step still runs: wherever a tool would be used, the step tells you exactly what to paste in or save out.

On this host you are the tool for: search the web, read web pages, search your archive, read archived articles, save the archive document, remove a superseded archive document, read signed-in pages, read files in your working folder, write files in your working folder, edit one row of a state file, run shell commands, run the corpus tool, and run steps in parallel. Each step says, at the point it needs it, what to paste or save. Nothing is silently skipped; a step that could not do something records it under `DEGRADED` in `run-status.md`.

## Before your first article: the settings that can stop a run or remove a file

Your pipeline was rendered with the choices listed in each orchestrator's **Decisions in Effect** table. Most only change style. These change whether a run waits for you or whether anything can be removed, so check them first:

- **Labels the archive scan requires in the research brief** (`handoffs.research_to_archive_scan.required_fields`): set in the profile. Name the exact labels your research step emits; a label that never appears makes the scan halt or degrade on every run.
- **What the archive scan does when a required field is missing** (`handoffs.research_to_archive_scan.on_missing`): name the missing inputs, ask the operator to supply them, resume on reply. Prompt-and-halt guarantees a complete brief but waits for a person; proceed-degraded never waits, which suits unattended runs, and marks the scan as weaker.
- **Archive scan tool budget per surface. Every read of any surface counts** (`budgets.archive_scan`): set in the profile. Bigger budgets find more prior coverage and cost time; smaller budgets are fast but can miss a duplicate in a large archive.
- **Discovery tool budgets per sub-step. Each step's cap is derived as the sum** (`budgets.discovery`): set in the profile. Set each sub-step; the cap is their sum, so the plan and the cap can never disagree. Lower sub-steps to save time.

This pipeline is set up to run **unattended**: a gate with a stated default resolves itself and logs a `NEEDS YOU` line in `run-status.md` instead of waiting. Read those lines after every run. Only the halts in the orchestrator's **Genuine Blocks** section stop a run.

To change any setting, edit your profile and rebuild (`python build.py --profile example-medium`). `docs/12-operator-decision-points.md` in the toolkit explains every option.

## A normal week

1. **Vet a topic** with discovery (see `INVOCATION.md`). A WRITE verdict ends with a kickoff script.
2. **Start a run**: paste the kickoff script, or start production with a topic of your own. It researches, checks your archive and builds a spine, then stops.
3. **Write the article.** This part is yours and the toolkit does not do it. Open `spine.md` in the run folder, write from it, and save your draft as `draft.md` in the same folder.
4. **Resume**, with the phrase the pause block gave you. The rest of the run edits what you wrote and packages it.
5. **Apply the edit sheet.** Work the numbered items in `edit-sheet.md`, dismissing any you disagree with, then read the audit report.
6. **Publish and share yourself**, following the publishing sequence in `publish-checklist.md`. Planned days: Monday (GENERAL), Wednesday (GENERAL), Friday (SERIES).
7. **Promote** the article in the published index after it is live, so the next run's duplicate check can see it.

**A run that stops after the spine has not failed.** It is waiting for you, and its folder is reserved ground: a discovery run in the meantime will not offer you the same topic again.

Each run writes everything to `output/YYYY-MM-DD-[slug]/`, including `run-status.md`. If a run stops, resume it from its folder: the assistant reloads from disk and needs no memory of the earlier session.

## When something goes wrong

- **A step file is missing:** re-copy the folder from this render, then resume from that step.
- **The run stopped on a gate:** the halt block names the exact phrases that continue it; they are also in `INVOCATION.md`.
- **A state file looks wrong:** correct the row in place and say so in your next run; never delete rows.
- **Coverage checks look stale:** run `python tools/corpus_tools.py check`, then promote any published article that is missing.
- **Anything else:** rebuild from the toolkit. The render is disposable; your state folder is not.
