# Concepts

The vocabulary the toolkit, its config and its rendered instructions use.

**Pipeline.** A sequence of steps an AI assistant runs from one invocation. The toolkit renders
three: **production** (topic to publish-ready article and distribution package),
**discovery** (is this topic worth writing, and at what angle), and **remediation**
(fixing and re-sharing an article that is already published). They run independently and
feed each other through files: discovery ends with a kickoff that starts a production run.

**Step.** One instruction file in a pipeline, such as `02-edit.md`. Each step reads its
inputs from disk, does one job, and writes one output file into the run folder.

**Orchestrator.** The first file of each pipeline. It lists the steps, holds the run-wide
rules (hard boundaries, gates, the quality gate, end-of-run writes), and tells the
assistant which step file to read next.

**Run folder.** Where one run writes everything: `output/YYYY-MM-DD-<slug>/` for production,
`output/discovery/YYYY-MM-DD-modeN-<topic-slug>/` for discovery. A run can be resumed from
its folder by a session with no memory of the original.

**Gate.** A check that can stop a run or change its course. Each gate has an `on_fail`
behaviour: `halt` (stop and wait for the operator), or `auto_default` (apply a stated
default, log it, continue). A halt names the exact override phrases the operator may type;
only those phrases count. The orchestrator's **Genuine Blocks** section lists every halt.

**Quality gate.** A mechanical check between drafting and titling that fixes what it can
and reports every count in a `QG RESULT` block.

**Advisory step.** A step that scores and reports but never halts or edits, such as the
audit.

**Handoff.** A named block one step writes and a later step reads. The build checks that
every required handoff is produced by an earlier enabled step.

**Profile.** One operator's configuration of one publication: which platform, subject
area and AI tool; which steps and features run; voice rules; operator options; pools;
cadence; and `empirical:` thresholds from the operator's own analytics.
(`profiles/<id>.yaml`)

**Platform.** A publishing platform, social destination or archive store, described as it
is for anyone who uses it: limits, fields, features, terminology, with a citation for every
claim. (`platforms/<id>.yaml`, `kind: publishing | social | archive`)

**Domain.** A subject area, described as it is on any platform: the named things that make
a topic concrete, tag pools, clichés to avoid, adjacent areas, voices to watch.
(`domains/<id>.yaml`)

**Host.** The AI tool that runs the rendered pipeline, described only by what it can do.
(`hosts/<id>.yaml`)

**Capability.** One thing a host can do: search the web, read an archive, write files, run
code. Every capability the rendered instructions use has a manual fallback, so a host with
none of them still runs the pipeline by pasting. See `docs/06-host-capabilities.md`.

**Identity.** Everything that names a real person or account: author, publications, series,
handles, archive IDs. Lives in `identity.local.yaml`, which is never committed.

**Feature.** Optional machinery switched on in a profile (`features:`), such as a topic
queue, a corpus index, or routing to external publications. A switched-off feature leaves
no trace in the rendered instructions.

**Operator decision point.** A choice the toolkit leaves to the operator, annotated in the
profile schema and listed in `docs/12-operator-decision-points.md`. Every rendered
orchestrator opens with the operator's choices in a **Decisions in Effect** table.

**Pool.** A list of options a rotation picks from, such as image styles or social hook
types. The number of entries is up to you.

**Rotation axis.** One independent dimension of variety across articles (style, palette,
hook, structure). Each axis picks the least recently used option that fits, and two
consecutive articles never repeat every axis one step owns.

**State file.** A file in `state/` that carries memory between runs: the rotation log, the
published index, the topic queue, the discovery log. Nothing is remembered in chat history;
every shipped host has `conversation_memory: false`. See `docs/07-state-files.md`.

**Provenance.** Every factual claim is `[VERIFIED]` (read this run, with a locator),
`[SECONDARY]` (reported by someone else; never quoted in a draft) or `[ASSERTED]` (no
reachable source; not evidence).

**Empirical value.** A number from the operator's own analytics or run history, recorded in
the profile with `status: measured` (with sample size, date and source file) or `asserted`.
Rendered instructions apply only measured values as evidence.
