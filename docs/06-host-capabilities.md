# Host capabilities

A host file declares what the AI tool running the pipeline can do. The build renders each
tool-dependent instruction twice in the templates, once for the tool and once as a manual
fallback, and keeps the one your host needs. No capability is ever assumed: the
`generic-chat` host has every capability off and still produces a pipeline a person can run
by pasting.

Declare a capability `true` only if the tool can actually do it in the session that runs the
pipeline. When in doubt, say `false`: a fallback is slower, never wrong.

Each section below says what the capability is for, which steps use it, and what the
rendered instructions do without it. The fallback wording lives in
`templates/partials/capability-fallback.md.j2`.

## web_search
Find current external sources. **Used by:** research, archive scan (publication-path pass
and zero-coverage confirmations), titles (keyphrase demand check), discovery archive gap,
discovery market, remediation. **Without it:** the step lists its exact queries for the
operator to run and paste back; unanswered findings are marked `UNVERIFIED (no web access)`.

## web_fetch
Read a specific web page. **Used by:** research, discovery market. **Without it:** the
step names the URLs and asks for their text; an unread source is `[SECONDARY]` at best.

## web_search_domain_filter
Restrict a search to named domains. **Used by:** archive scan, discovery archive gap.
**Without it:** the domain goes into the query text and off-domain results are treated as
noise, not evidence.

## archive_search
Search the operator's archive of published articles (a document-store folder, for
example). **Used by:** archive scan, discovery archive gap, archive document, remediation.
**Without it:** the operator pastes an archive index (`state/archive-index.md`: one line per
article) and the step classifies against that.

## archive_read
Read one archived article in full. **Used by:** archive scan, discovery archive gap,
archive document (verification), remediation. **Without it:** the operator pastes each
candidate's text when asked; each paste counts against the read budget.

## archive_write
Create a document in the archive. **Used by:** archive document, remediation.
**Without it:** the step outputs the full document for the operator to save under the
given title.

## archive_trash
Move an archive document to trash (reversible). **Used by:** archive document, when a
verified replacement supersedes an older copy of the same article, and only as the
profile's `archive.replace_predecessor` allows. **Without it:** nothing is ever removed;
each predecessor is listed for manual removal. Run the archive document step under a
permission mode that asks before each tool call when this is on.

## archive_pagination
Follow a "next page" token on search results. **Used by:** archive scan, discovery
archive gap. **Without it:** every search is treated as possibly truncated, and no absence
claim rests on a single page.

## authenticated_browser
Read pages as the signed-in operator (member-only articles, the platform's stats pages).
**Used by:** research, archive scan, the provenance rules, the promote step. **Without it:**
the operator opens the page and pastes its text; a member-only article is never reported
unreachable before asking.

## image_generation
Generate images directly. `prompt_dialect` names the generator whose prompt conventions to
follow. **Used by:** images. **Without it:** every prompt is output as a fenced block for
the operator to paste into the generator of their choice. (No shipped host enables it; the
rendered prompts are written to be pasted.)

## file_read
Read files in the working folder. **Used by:** every step reads its inputs from disk; state
files; step lookup. **Without it:** the operator pastes each step file and each input when
asked; a missing state file is treated as empty and said so.

## file_write
Write files in the working folder. **Used by:** every step writes its output; run-status;
state appends. **Without it:** each output is emitted as a fenced block headed
`SAVE AS <path>` or `APPEND TO <path>` for the operator to save.

## state_edit_in_place
Change one row of a state file without rewriting the rest. **Used by:** distribution
(completes the rotation row), end-of-run writes (queue status), discovery kickoff (queue
`Checked` date), open-decisions flag counts. **Without it:** the step emits an
`EDIT IN <file>` block naming the row and its new values.

## shell
Run shell commands (`ls`, `grep`, `wc`). **Used by:** step lookup, mechanical checks (em
dash, heading and word counts). **Without it:** the check is done by reading the text, and
the output says which method was used.

## code_execution
Run Python, specifically `tools/corpus_tools.py` (ADR-011). **Used by:** archive scan and
discovery (freshness gate, committed set), discovery input and kickoff (topic queue), the
promote step (corpus rebuild and lint). **Without it:** each call site describes the same
check done by hand, and the output says it ran by hand. The tool is an accelerator, never
the only path.

## subagents
Run independent steps in parallel. **Used by:** the steps listed in
`profile.pipeline.parallel_steps` (titles, images and tags in the example), research
fan-out. **Without it:** the steps run one after another; none reads another's output, so
the order does not change the result.

## conversation_memory
Always `false` on every shipped host, and the schema enforces it. Pipeline memory lives in
state files so a run can be resumed by a session that has never seen the previous one.

## long_context_tokens
How much text the tool can hold at once. Informational; used by the runbook to warn when a
state file is likely too large to read whole.
