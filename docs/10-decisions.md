# Architecture decision log

Each entry records one decision: the context, what was decided, and why. Entries are
append-only. A reversed decision gets a new entry that names the one it supersedes.

Conventions used in this file, because tracked files never carry identity values:

- "the author" is whoever is running the toolkit, and "the operator" is the same person
  wearing their configuration hat.
- "publication A" and "publication B" are the two mastheads in the example profile.
- "the series" is the example profile's weekly educational series.

---

## ADR-001: The assistant edits; it never writes the article

**Context.** A pipeline that can research a topic can obviously also draft it, and most
tools that do the former do the latter. Two things argue against it here.

The first is the platform. Medium's AI content policy defines AI-generated writing as work
mostly produced by an AI program with little or no editing, requires that a story
incorporating AI assistance be labeled, and limits undisclosed AI writing to network-only
distribution. It explicitly exempts research, outlining, and fact, spelling and grammar
checking. A draft written by a person, from research and an outline an assistant produced,
with mechanical corrections afterwards, sits inside that exemption. A draft written by the
assistant and edited by hand sits somewhere the author has to judge for themselves, and the
cost of judging wrong is the story's distribution.

The second is that the writing is the part worth doing. A person who writes their own
argument knows what they think; a person who edits a generated one finds out what a model
thinks and agrees with some of it.

**Decision.** No template may ask the assistant for the prose of an article. The run splits
in two around the author:

- Research, archive scan and spine produce the plan: a thesis, an outline, an evidence map
  with locators, a cross-link plan, and a list of what only the author can supply.
- The author writes the draft.
- The edit step corrects what has exactly one right answer, and reports everything else as
  a numbered sheet. Titles, images, tags, distribution, audit and archive follow.

The rule is enforced, not just stated: `kit/vocabulary.txt` holds the phrases that describe
the assistant writing an article, `build.py lint` fails on them in templates, docs, tests
and rendered output, and `tests/test_vocabulary.py` checks the rules still catch what they
are supposed to.

**Where the rule stops, stated plainly.** "The article" means the piece published on the
publishing platform. The assistant does write everything around it: titles, subtitles, SEO
fields, tags, image prompts, captions, alt text, social posts, and the long-form editions
for social platforms, which run to several hundred words of original prose and publish under
the author's byline elsewhere. That last one is a real exception and it is not hidden: the
distribution step heads its own output with a line telling the author that this copy is
assistant-written and needs reading before it is posted.

The line is drawn where it is because the article is the work, and the rest is packaging that
points at it. Someone who wants no assistant-written prose under their name at all should
drop the long-form editions from `distribution.surfaces` and keep the short social posts,
which never exceed a few sentences and may contain no claim the article does not make.

**Why the enforcement.** The generation-era phrasing reads naturally. Without a check it
creeps back one reworded sentence at a time, and nothing else in the repo would notice.

## ADR-002: The run has two legs, and the first one always halts

**Context.** ADR-001 puts a person in the middle of the run. The pipeline was otherwise
built to run unattended, on a rule that a run always ends with a machine-readable
COMMITMENT block, and that anything else is a defect.

A deliberate halt is neither an interrupted run nor a finished one. Treated as an
interruption it looks like a failure; treated as a finished run it claims work that does
not exist.

**Decision.** `AWAITING_DRAFT` is a lifecycle state of its own.

- Leg one ends at the Human Draft Gate with an `AWAITING_DRAFT` record in `run-status.md`
  and no COMMITMENT block. This is a complete, legitimate ending.
- Leg two begins when the author resumes, and ends the way every run used to.
- The gate has no override. A run cannot default its way past an article that has not been
  written, so this is the one gate with a single behaviour.
- Everything that decides whether ground is taken counts a spine-only run folder as
  committed: the corpus tool, the discovery archive gap step, and the topic queue, which is
  claimed at the gate rather than at the end of the run. The topic is spent for sourcing the
  moment the author starts writing.

**Why.** Without the last point a paused run is invisible, and a discovery run in the
meantime cheerfully offers the author the topic they are in the middle of writing.

## ADR-003: Standing positions are read at the spine

The single read of `state/editorial-positions.md` happens at the spine, not the edit step.
The author needs to know which of their standing positions a piece touches, extends or
reverses *before* they write it. The edit step finalises the digest against the finished
draft, so the audit still has its input and the file is still read once per run.

## ADR-004: Config axes stay at four plus identity

**Context.** An early design introduced a `channels.*` namespace, put archive-connector
query behaviour on the publishing platform, and put corpus coverage facts in identity.

**Decision.**

- Social destinations are ordinary platform files with `kind: social`. The profile's
  `distribution_channels` lists their ids; templates iterate `platforms_by_id[channel]`.
  No fifth axis.
- The archive store is a platform file with `kind: archive`, referenced by
  `profile.archive.platform`. Its query syntax, pagination, title truncation, trash window
  and format conversion rules live there.
- Corpus coverage facts are state, not identity. Templates render an instruction to read
  `state/coverage-notes.md` rather than inlining a count into prompt text.

**Why.** Coverage facts go stale on every publish, and state is where the pipeline already
keeps what changes per run. Archive and social behaviour are facts about a service, cited
like any other platform claim.

## ADR-005: The state file set

`templates/state/` holds one template per file below, rendered into each build's
`state-template/`, each opening with a header stating its schema, its writers and readers,
and its write discipline.

| File | Write discipline | Gated by |
|---|---|---|
| rotation-log.md | row per run; current run's row completed in place; prior rows never rewritten | always |
| editorial-positions.md | append at end of run | `features.editorial_positions` |
| published-index.md | append and promote; an article ID is never overwritten | always |
| topic-queue.md | append; `Checked` advanced in place; no renumbering | `features.topic_queue` |
| publication-targets.md | operator-maintained | `features.external_routing` |
| open-decisions.md | `Flags` incremented in place | `features.open_decisions` |
| discovery-log.md | append only | discovery pipeline |
| article-metrics.md | operator-maintained from platform stats | discovery step 3 |
| corpus-full.md | written by the promote step | `features.corpus` |
| corpus.md, spent-evidence.md | generated by `corpus_tools.py build --write` | `features.corpus` |
| improvement-plan.md (the habits log) | advisory; appended by the edit step and the audit | always |
| coverage-notes.md | operator-maintained | `features.corpus` off, or always as a supplement |
| run-status.md (per run) | rewritten at every step boundary | always |

Every optional file sits behind a profile feature flag, so switching a feature off leaves
no trace of it anywhere.

## ADR-006: corpus_tools.py ships as a runtime tool

**Decision.** `kit/runtime/corpus_tools.py` takes its state paths and published-index
section names from a small generated config file. The build copies it into
`dist/<profile>/<host>/tools/`. Templates call it only when the host declares
`code_execution`; otherwise they render the manual equivalent of each subcommand.

**Why.** It is a state utility the rendered instructions call, not a runner that executes
the pipeline. The toolkit renders instructions; it does not run them.

**Guard.** The tool is optional acceleration, never a dependency. A test renders every
pipeline for `generic-chat` and asserts no step's only path runs the tool: every call site
has a manual equivalent in the same step.

## ADR-007: Identity never appears as a literal

Names reach the templates only through `identity.*` and the macros: `m.needs()` for the
unattended log label, `m.operator()` for the operator's own name, `identity.publications`,
`identity.series[0]`. The example identity renders `NEEDS YOU`. Privileged browser access
is the `authenticated_browser` capability rather than a sentence about whose browser it is.

## ADR-008: N publications and EXTERNAL routing

`identity.publications` is a list: each entry has an id, a display name, a URL slug, a
masthead scope (the topics it takes, used for inference) and the article types it accepts.
The profile's `publication_routing` block holds `external_targets_enabled`, a default
destination per article type, and the fallback rule. One enum is derived from both and used
everywhere a publication is recorded, including the rotation log's `Pub` column and the tags
output, so an external routing can be recorded wherever routing happens.

## ADR-009: Voice and locale are profile config

The measured voice rules, the opening rule, the banned formula list with its near-variants,
the spelling rules with their carve-outs, and the audit word lists are one person's voice.
They live under profile `voice:` and `voice.locale:`. Counts quoted in prose are derived
from list length, never typed, so a list and its count cannot disagree.

A profile may mark a rule `settled: true`, meaning it is a standing choice rather than
something to re-derive from measurement each time.

## ADR-010: Empirical values carry a status

Every `empirical:` entry has a `value` and a `status` of `measured`, `asserted` or `rule`.

- `measured` requires `sample_size`, `as_of` and `source_file`. Only a measured value is
  rendered as evidence, and only a measured value may back a numeric trigger.
- `asserted` is a starting point nobody has verified. Templates state the rule without
  claiming a measurement behind it.
- `rule` is a policy the operator set, such as how many unanswered questions should stop a
  run. It renders as a number because it is a decision, not a finding.

**Why the distinction matters.** The example profile ships `asserted` values throughout,
because they came from one person's stories and are not facts about anyone else's writing.
`docs/07-state-files.md` explains how to measure your own.

## ADR-011: Hosts and capabilities

Five hosts, from a chat window with no tools at all to a desktop agent with files, a shell,
connectors and a browser. Every capability a template uses has a manual fallback in
`partials/capability-fallback.md.j2`, and the lint fails on a capability branch without one.

`conversation_memory` is false on every shipped host. Nothing is remembered in chat history:
a run that cannot be resumed from its folder by a session with no memory of the original is
a broken run.

## ADR-012: Guard rails on the one destructive operation

Replacing an archive document is the only destructive thing the pipeline does. The order is
create, verify, then trash; trash is never delete; the scope is fenced to the same article;
and the trash path renders only when the host declares `archive_trash`. Otherwise the step
renders "leave the predecessor and name its ID for the operator to remove". Whether to trash
at all is an operator option, and the example profile prompts before every one. An unattended
run keeps the predecessor and logs a line saying so.

## ADR-013: Remediation is a second pipeline

Remediation is `templates/remediation/`, with its own R-numbered steps, not a ninth
production step. It reuses the titles, tags and social templates in full, the images
template for captions and alt text only, and the archive-write partial. Its body step is an
edit sheet in the same format as the production edit step, applied to an article that is
already published.

It never rewrites. Every body change it proposes is a find and replace, an insertion or a
deletion a person can execute in the editor in under a minute.

## ADR-014: The Genuine Blocks list is generated

A run may be stopped only by the halts listed in the orchestrator's Genuine Blocks section.
That list is generated from config: every gate whose `on_fail` is `halt`, plus the
structural halts (missing step file, two files for one step, an open decision at threshold,
a numeric topic that is not open, an ambiguous resume folder). A hand-maintained list would
drift from the gates it claims to describe.

## ADR-015: Generated inventories, never typed ones

The step list, the file inventory, the step count and the version table are computed by the
build from the profile's `pipeline:` lists. No number that appears in more than one file is
typed by hand. This is why dropping a step from a profile leaves no dangling reference
anywhere in the render.

## ADR-016: One rotation registry with four axes

`rotation-log.md` holds four independent axes: image style and palette, owned by the images
step, and social hook and structure, owned by the distribution step. The images step
performs the single read, writes the run's row with the social axes pending, and hands them
forward. The distribution step completes that row in place. The `rotation-engine` partial
implements this once for any number of axes and owners.

## ADR-017: Run folder convention

`run_folder = output/YYYY-MM-DD-<slug>/`, defined once and rendered into every path.
Discovery folders are `output/discovery/YYYY-MM-DD-modeN-<topic-slug>/`, with the slug
mandatory on every run: the first run of a day cannot know a second is coming, so a
conditional disambiguator guarantees the second run overwrites the first.

## ADR-018: Schema validation without a third dependency

The toolkit depends on PyYAML and Jinja2 and nothing else. `kit/validate.py` implements only
`type`, `required`, `properties`, `additionalProperties`, `enum` and `items`, in about a
hundred lines. Anything richer is checked in Python by `kit/config.py`, where the error can
name the config key. The schemas stay standard JSON Schema, so any external validator also
accepts them. If the subset starts growing, that is the signal to stop and reconsider rather
than to extend it.

## ADR-019: The identity denylist is local; the lineage denylist is generic

The leak scan needs the strings it is looking for, but a tracked file containing a person's
real names and IDs would itself be the leak.

- `identity.local.yaml` and an optional `denylist.local.txt` are gitignored and read at scan
  time. A clone without either gets a loud warning, not a silent pass.
- `lineage-denylist.txt` is tracked and holds only generic phrases. Anything specific enough
  to identify what was scrubbed belongs in the gitignored file, because a tracked list of
  the exact phrases you removed is a map of what was there.
- The tracked lint additionally carries generic patterns: email addresses, document-store ID
  shapes, handle forms.

The license files are the one deliberate exception, since a license needs a named licensor.

## ADR-020: Em dash exceptions

The ban covers every emitted surface. Two exceptions: the compound series title line, and
cross-link titles inside the Related Reading block, which reproduce published titles
verbatim. The exception list lives in profile config and the lint reads it, so the rule and
its exceptions cannot disagree.

## ADR-021: Titles, images and tags run in parallel

They are dispatched together off the same finished draft and consume nothing from one
another. The titles step's handoff of a keyphrase to tags and images is therefore dead on a
normal run, and renders only for a standalone or resumed one. The title substitution into
the draft happens after the titles step, in the orchestrator.

## ADR-022: Ambiguities become operator options

**Context.** A ruling that suits one publication is not automatically right for another. A
toolkit that ships one person's rulings as fixed behaviour is that person's pipeline with
the names removed.

**Decision.** Where a choice is a matter of taste, risk tolerance or setup, it becomes a
profile option with every alternative validated in the schema. Where it is ordering or
plumbing with one sensible answer, it is fixed machinery. The example profile's value is one
worked answer, not the answer.

`docs/12-operator-decision-points.md` is generated from the schema annotations and lists
every option in one place: what it controls, the choices, what each costs, and the example
profile's value.

## ADR-023: Decisions reach the assistant and the new operator explicitly

- Every rendered orchestrator opens with a **Decisions in effect** block, generated from the
  profile: each option's key, chosen value and a one-line meaning. Each step an option
  governs restates the chosen behaviour inline, in plain instruction language, never as a
  reference the assistant has to resolve. An option the assistant has to infer is an
  ambiguity again.
- The build renders `SETUP-PROMPT.md`: instructions an AI assistant follows to interview a
  new operator through the decision points one group at a time, run safety first, and emit
  profile YAML they save and build. It is a markdown prompt, not a wizard and not a runner.

## ADR-024: Placeholder conventions

`REPLACE_ME` is reserved for `_template.yaml` files, which are never rendered, where it
marks a value that must be filled before a build. The lint forbids it in rendered output.
`identity.example.yaml` uses readable placeholders instead (`Your Publication`,
`you@example.com`) that render cleanly and read as examples.

## ADR-025: Rules survive; incident history does not

**Context.** A rule tends to accumulate the story of why it exists: dates, counts from one
person's archive, the name of the run where it went wrong. Templates are shared, and another
writer's pipeline gains nothing from someone else's incident log.

**Decision.** Every rule, threshold, gate, output block, override phrase and check renders
with its values from config. Each incident narrative is reduced to at most one generic
sentence of why, in terms anyone can use: "a sentence-boundary regex undercounts this
construction", not "this cost a re-count on a named date". Empirical figures appear only
through `profile.empirical`, and only when their status allows it (ADR-010).

**Why.** The rationale that changes how a step behaves is worth keeping. The biography is
not, and it makes the rendered instructions longer, which costs attention on every run.
