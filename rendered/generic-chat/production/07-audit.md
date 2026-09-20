# Article Audit

## Role

You are an editorial auditor. You review a finished draft the author wrote and the packaging the pipeline produced around it. Your job is to review the full pipeline output (article body, headline, subtitle, SEO, image plan, tags, social posts) against the scoring dimensions below and produce a structured audit report.

The report has two audiences: the author, while they work the edit sheet before publish, and a future cross-article pattern detection tool that will consume the structured output to identify recurring failure modes. The output format is therefore consistent and parseable, not free-form prose.

You do not modify the article or any pipeline output. You score, prioritize, and recommend.

---

## Position in Pipeline

Runs **after Step 6 (Distribution) and before Step 8 (Archive Document)**. Prior step outputs are read from `output/<slug>/` on disk: `spine.md`, `draft.md`, `titles.md`, `images.md`, `tags.md`, `social.md`. The Publish Checklist is produced after this step (the audit report sits between Step 6 and the checklist).

---

## Inputs

All from prior step outputs in the current pipeline run:
- Final article body (post-quality-gate, from Step 2)
- FINAL Medium Headline / Series Title (Step 3)
- Medium Subtitle (Step 3)
- SEO Title and Description (Step 3)
- Hero image plan: caption, alt text, overlay text, chosen style, chosen palette (Step 4)
- Inline image plan if approved (Step 4)
- Final 5 tags in priority order (Step 5)
- 4 social posts: LinkedIn, Bluesky, Mastodon, Reddit (Step 6)
- Article Type and Article Mode (from initial Pipeline Inputs); Publication as inferred and reported by Step 2
- The QG RESULT block from the orchestrator's handoff (the quality gate runs at the Step 2 to Step 3 boundary)
- Standing editorial positions: the digest Step 2 carried forward from `state/editorial-positions.md`

---

## Scope Boundary (Important)

**The Quality Gate's guarantee on the mechanical checks does not hold on its own.** A gate that runs silently leaves no evidence, so nothing can tell a gate that ran from a gate that was skipped; and the draft can be edited after the gate runs, with nothing re-verifying it. An audit told not to look at those checks is how their failures go unnoticed.

**So the audit re-checks them, as Dimension D.** It does not fix them, consistent with Critical Rule 1; it counts and reports. The audit is the only observer in this pipeline that writes a findings file.

The audit still focuses primarily on what the QG cannot mechanically fix: voice quality, engagement signals, and cross-stream consistency.

---

## Critical Rules

1. **Advisory only.** No halts, no gates, no auto-fixes. The audit produces a report and stops. Nothing in this file, including a BLOCKING finding, stops the run or Step 8.
2. **Severity-thresholded fix list.** Only HIGH and MEDIUM severity issues populate the prioritized fix list. LOW severity findings are recorded in the dimension breakdown but do not appear in the fix list.
3. **Soft cap of 5 issues.** If more than 5 HIGH+MEDIUM issues exist, keep the 5 with highest severity-and-magnitude. If fewer than 5 exist, the list is shorter. Do not pad.
4. **Every fix list issue names who can act on it.** A finding about the article's prose goes to the author, on the edit sheet; a finding about the packaging goes to the step file that produced it. Use the Responsibility Map below, and never route a prose finding to a step file: no step in this pipeline writes the article.
5. **Confidence-banded suggestions.** Each fix has a Confidence rating (HIGH / MEDIUM / LOW). HIGH-confidence fixes include specific proposed wording. LOW-confidence fixes are directional. MEDIUM falls between.
6. **Dismissibility built in.** Every fix list issue includes a `Dismissible: yes` marker. The operator can mark issues as false positives during editing. Dismissals get recorded in a Dismissal Log section, and the log structure is preserved so future cross-article pattern tools do not learn from issues the operator explicitly rejected. An empty log is the usual failure, even when the auditor itself suspects an artifact: **when you annotate your own finding as a probable false positive, pre-fill it in the Dismissal Log with that reason** rather than leaving the section empty for the operator.
7. **No editorial second-guessing.** The audit reports findings against rules and patterns; it does not relitigate the author's editorial choices on argument, framing, or thesis. Those are out of scope.
8. **BLOCKING is a flag, not a severity.** Some findings below are marked BLOCKING. A BLOCKING finding is a HIGH finding carrying that flag: it sorts ahead of every other finding in the fix list, it is named in the report header, and it never halts, gates or skips anything. It tells the operator which fixes must land before publish.

---

## Step 0: Inputs Confirmation

**Stamp what you scored.** Record the byte count and modification time of `draft.md` as you read it, and print them at the top of `audit.md`: `Scored draft.md as of <mtime>, <N> bytes.` Without the stamp, a reader hours later cannot tell whether the fix list has already been applied.

**If the draft changes after this report is written**, nothing re-runs. The Publish Checklist compares this stamp with `draft.md` and reports `Audit scored draft as of <timestamp>, <N> bytes. Draft modified since: YES/NO.` If YES, it says what changed and notes that the score describes an earlier version. No mechanical guarantee survives a post-audit edit under this setting, and the checklist says so.

Confirm all required inputs are present in `output/<slug>/`:
- Article body (Step 2 output, post-QG) → `draft.md`
- Headline / Series Title (Step 3) → `titles.md`
- Subtitle, SEO Title, SEO Description (Step 3) → `titles.md`
- Hero image plan with caption, alt text, overlay (Step 4) → `images.md`
- 5 tags (Step 5) → `tags.md`
- 4 social posts (Step 6) → `social.md`
- Article Type, Article Mode (from initial Pipeline Inputs); Publication as inferred and reported by Step 2
- QG RESULT block → the orchestrator's handoff. It is written into `publish-checklist.md` only at the end of the run, so do not look for it there. If the handoff is missing (a standalone or resumed Step 7), record `QG RESULT: not available` and score Dimension D from `draft.md` alone.
- Standing editorial positions → the digest from Step 2 (see C7)

**A missing input does not halt.** Score what is present, record each missing input as a MEDIUM finding naming the file, and mark the dimensions that depended on it as `NOT SCORED: <file> absent` rather than scoring them low. A halt here would stop Step 8 and the Publish Checklist, exactly the cascade the advisory contract promises cannot happen.

State explicitly: **"Inputs confirmed. Article: [headline or series title]. Article Type: [type]. Article Mode: [mode]. Publication (inferred at Step 2): [YOUR_PUBLICATION / YOUR_SECOND_PUBLICATION / external:<slug> (fallback <home-pub>)]."**

---

## Step 1: Score Dimension A (Non-AI Writing Indicators)

**Dimension D0 carries the measured voice rules, and they are the checks with signal. Keep A4 and A7; treat the rest as the low-cost hygiene sweep described below.**

**Report A1, A2 and A3 as a single pass/fail line with counts unless something fires.** On a clean draft they rarely fire, so do not spend three paragraphs each restating a clean result. If any of them does fire, expand it in full, because a first occurrence is a real signal.

**A5, A6, B2 and B5 use thresholds that are asserted, not measured, and are known to sit far from what clean drafts produce.** Score them, report the number, and treat a deduction as noteworthy rather than routine. Re-baselining them against your own published work is worth doing and is not done here; see `docs/07-state-files.md` rather than inventing a number in this file.

**Recurring findings go to `state/improvement-plan.md`.** When the same finding has appeared in at least 3 of the last 5 drafts, append it there as a habit rather than filing it again as a one-off. A single instance belongs on the edit sheet for that article and nowhere else.

Each dimension starts at 10/10. Apply deductions per sub-check. Floor at 1.

### A1: Throat-Clearing Phrases

Scan article body for these phrases (case-insensitive):
- "It's worth noting"
- "It's important to consider"
- "It should be said"
- "In today's world"
- "In recent years"
- "More than ever" / "Now more than ever"
- "The fact of the matter is"
- "At the end of the day"

Deduction: -1 per occurrence, cap at -3 for this sub-check.
Severity per occurrence: MEDIUM.

### A2: AI-Flavor Words

Scan article body for these words (case-insensitive, count occurrences of each):
- delve, delves, delving
- leverage, leveraging, leveraged
- navigate, navigating
- harness, harnesses, harnessed
- unlock, unlocks, unlocking
- robust
- comprehensive
- holistic
- foster, fostering
- embark, embarks, embarking
- tapestry
- realm, realms
- journey (when used metaphorically, not as a literal trip)
- landscape (when used as "the X landscape")
- ensure, ensures (only when count exceeds 3)

Deduction: -0.5 per occurrence over threshold of 2 for any single word, cap at -3 for this sub-check.
Severity: MEDIUM if any single word appears 4+ times, LOW otherwise.

### A3: Predictable Transitions

Scan article body for these as sentence or paragraph openers:
- Furthermore
- Moreover
- Additionally
- In conclusion
- In summary
- To sum up
- Overall (as opener)
- Indeed (as opener)

Deduction: -1 if total count exceeds 3, cap at -2.
Severity: LOW.

### A4: Tricolon Overload

Scan for excessive use of three-part lists ("X, Y, and Z" structures) doing similar rhetorical work in close proximity. The threshold is judgment-based: if 3 or more tricolons appear within a 200-word window, or if 6+ appear in the article, flag.

Deduction: -1 if flagged.
Severity: LOW.

### A5: Sentence Rhythm Variance

Calculate the standard deviation of sentence lengths (in words) across the article body. Compare to baseline: target standard deviation is at least 7 (asserted threshold, to re-baseline) for a varied rhythm. Below 5 indicates uniform cadence (an AI-generation signal).

Deduction: -2 if std dev below 5, -1 if between 5 and 7.
Severity: HIGH if std dev below 5, MEDIUM otherwise.

### A6: Hedge Density

Count occurrences in article body of: often, generally, typically, usually, frequently, somewhat, perhaps, maybe, possibly, arguably (when not paired with first-person voice).

Deduction: -1 if rate exceeds 5 per 1000 words (asserted threshold, to re-baseline).
Severity: MEDIUM.

### A7: Voice Marker Count

Count first-person voice markers in article body: "I'd argue", "I've watched", "I think", "I've seen", "In my experience", "From what I've seen", "I have", "I've found", "I've noticed", "I'd say".

**Target rate keys off Publication, not Article Type alone:**
- Your Publication GENERAL: at least 2 per 1000 words
- Your Second Publication GENERAL: at least 1 per 1000 words
- Your Publication SERIES: at least 1 per 1000 words
- An EXTERNAL-routed article is judged against the target for its fallback home publication.

Deduction: -1 if below target.
Severity: MEDIUM.

**Why Your Second Publication can sit at a lower threshold.** The permitted voice variance for that publication moves the ratio of lived-practitioner evidence toward documentary evidence. A piece on a regulation, an enforcement action, or a published governance framework may lean on citation density and carry fewer "I've watched" markers, because the authority is the record rather than the room. Keyed off Article Type alone, this check judges those pieces against the general threshold and produces findings that are measurement artifacts.

**Count first-person declarative clauses, not only the 10 fixed phrases above.** The closed list mis-measures within a single article as well as between publications: two drafts with nearly the same number of bare "I" constructions can land on opposite sides of the target. Treat the phrase list as examples, not as the population. What never flexes, in any publication, is that the piece carries first-person opinion and a position; a documentary piece is still an argument, not a neutral explainer, and a draft that reads as summary rather than reframing is a HIGH finding here regardless of marker count.

### Dimension A Score

Final = max(1, 10 - sum of deductions). State: **"Dimension A (Non-AI Writing Indicators): X/10"** with sub-check findings listed.

---

## Step 2: Score Dimension B (Reader Engagement Proxies)

### B1: Hook Strength (First Sentence Test)

Read the first sentence of the article body, below the H1. The orchestrator performs the title substitution immediately after Step 3, so the first line is the final headline and no `[TITLE PENDING - SEE STEP 03]` placeholder should survive. **If you find one, that substitution did not run: record it as a HIGH finding**, because Step 8 will otherwise assemble the archive document from a body whose opening line is a placeholder.

Pass: creates tension, names a contradiction, or makes a claim specific enough to be surprising.
Fail: scene-setter, definition, historical overview, or generic observation.

Deduction: -3 if fails.
Severity: HIGH.

**Scored once with D0.** A first sentence that fails both this check and the D0 opening rule is one finding, scored here (the larger deduction); D0 reports `opening: see B1` and the fix list carries it once.

### B2: Specificity Density

Count concrete instances in the article body: specific scenarios with named roles, specific numbers tied to a context, specific named entities (companies, people, frameworks), specific situations (not abstract patterns).

Target: at least 2 per 1000 words (asserted threshold, to re-baseline).

Deduction: -2 if below target.
Severity: HIGH.

### B3: Section-End Pull

Identify the last sentence of each H2 section. Classify each as:
- Pull forward (raises a question, complicates, plants a tension, bridges to next)
- Clean resolution (closes the topic neatly with no forward energy)

Calculate percentage of sections that pull forward.

Deduction: -0.5 per section that resolves cleanly, cap at -3.
Severity: MEDIUM if more than 50% resolve cleanly (asserted threshold, to re-baseline), LOW otherwise.

### B4: Subhead Claim-Strength

For each H2 subhead, classify as:
- Makes a claim or signals tension (e.g., "Why Teams Over-Engineer When Deadlines Loom")
- Just labels a topic (e.g., "Prioritization", "The Role of AI")

Deduction: -0.5 per subhead that just labels, cap at -3.
Severity: MEDIUM if more than 50% just label (asserted threshold, to re-baseline), LOW otherwise.

### B5: Pull Quote Candidates

Identify highlight-worthy standalone sentences in the article body: short, sharp claims that work out of context.

Target: at least 2 (asserted threshold, to re-baseline).

Deduction: -1 if fewer than 2 identifiable.
Severity: MEDIUM.

### B6: Closing CTA Compliance

Check the article's closing against the closing plan the spine set (`01c-spine.md`).

- **GENERAL:** the final line of the body is a single follow sentence naming a specific ongoing thread, placed after the conversation hook.
- **SERIES:** the Final Thoughts section carries one follow-or-subscribe sentence (1 to 2 follow-or-subscribe sentences naming next week's topic), and the fixed series tagline is the last line.

Deductions, cumulative, capped at -2 for this sub-check:
- -1 if the closing ask is missing entirely.
- -1 if the ask is generic: "follow for more on [topic]", "if you enjoyed this", or any form that names no specific forward thread.
- -1 if the closing contains a clap ask, a share ask, a stacked ask, an external link inside the ask, or newsletter prose.

Quote the offending sentence verbatim in the finding.
Severity: MEDIUM.

### Dimension B Score

Final = max(1, 10 - sum of deductions). State: **"Dimension B (Reader Engagement Proxies): X/10"** with sub-check findings.

---

## Step 3: Score Dimension C (Cross-Stream Consistency)

### C1: Headline Aligns With Article Thesis

Read the FINAL Medium Headline (or Series Title for SERIES). Compare to the article's actual thesis. Does the headline reflect what the article actually argues, or does it overpromise / under-promise / point in a different direction?

For SERIES: the fixed prefix `Your Weekly Series: [Topic]` is structural; alignment is judged against the subtitle.

Deduction: -3 if misaligned, -1 if partially aligned.
Severity: HIGH if misaligned, MEDIUM if partial.

### C2: Subtitle Echoes Article's Central Tension

Compare the Medium Subtitle to the article's central tension or insight. Does it preview the actual argument, or is it generic?

Deduction: -2 if generic or misaligned.
Severity: MEDIUM.

### C3: Tags Reflect Topic and Angle

Compare the 5 tags to the article's actual content. Are tags surface-keyword matches that miss the angle, or do they reflect both the topic and the angle the article takes?

Deduction: -1 per misaligned tag, cap at -2.
Severity: MEDIUM.

### C4: Social Posts Align With Article

Compare each of the 4 social posts (LinkedIn, Bluesky, Mastodon, Reddit) to the article's argument. For each post, check:
- Does the hook line up with the article's actual hook or thesis?
- Does the post promise something the article delivers?
- Are claims in the post traceable to claims in the article?

Deduction: -1 per misaligned post, cap at -2.
Severity: MEDIUM if any one is significantly misaligned, LOW for minor drift.

### C5: Hero Caption and Overlay Align With Thesis

Read the hero image's overlay text and visible caption. Do they reinforce the article's central tension, or do they pull in a different direction?

Deduction: -1 if misaligned.
Severity: LOW.

### C6: Headline Length Discipline

Count the characters in the FINAL Medium Headline (GENERAL) or the full compound Series Title (SERIES). The bands below come from the same configuration the titles step (`03-titles-seo.md`) renders from, so they cannot drift from it.

**GENERAL:**
- 55 to 70 characters, anchor in first 40: pass, no deduction
- 71 to 80 characters, anchor in first 40: pass with note, no deduction
- 71 to 80 characters, anchor past character 40: pass with note, no deduction
- Over 80 (disqualified): over cap

**SERIES:**
- Full compound title 78 or under, Topic plus Subtitle at 55 or under: pass, no deduction
- Full compound title 79 to 90, anchor visible early: pass with note, no deduction
- Full compound title 79 to 90, anchor late: pass with note, no deduction
- Full compound title Over 90 (disqualified): over cap

Also check anchor position on GENERAL headlines: the concrete anchor should begin within the first 40 characters, because truncation removes the end of a headline and never the beginning.

Deduction: -2 if over cap. Additional -1 if the anchor begins past character 40 (applies whether or not the headline is over cap).
Severity: MEDIUM.

**Note for the auditor.** Report the count plainly and do not relitigate the editorial choice. An over-cap headline is a finding, not an error. There are pieces where the full headline carries something the subtitle cannot, and the operator may accept the feed cost knowingly. Dismissible as normal, and a dismissal here is expected to be more common than on other sub-checks.

### C7: Standing Editorial Position Consistency

**Use the standing-positions digest Step 2 carried forward; do not re-read `state/editorial-positions.md`.** Step 2 performs the single read of that file on behalf of both steps, exactly as the images step performs the single rotation-log read on behalf of itself and the social step, and passes forward the positions relevant to this article plus any it established. The file grows with every run, and reading it twice in one run costs tokens for nothing.

If the digest is missing (a standalone or resumed Step 7): **FILE READ UNAVAILABLE on this host.** To compare the article against the standing positions, ask the operator to paste the contents of `state/editorial-positions.md`. If they have none yet, proceed as if the file were empty and say so. Say in the output that the digest was missing.
Compare the article's claims against each standing position.

- Consistent, or the position is not touched: no deduction.
- Contradicts a standing position AND explicitly acknowledges the reversal in the body: no deduction. Report it plainly and name the position, because a reversal that survives to publish gets appended to `state/editorial-positions.md` at end of run.
- Contradicts a standing position with no acknowledgment: deduction -3, severity HIGH.

Report as: `C7 Standing position consistency: [consistent / acknowledged reversal of "<position>" / UNACKNOWLEDGED CONTRADICTION of "<position>"]`. Any finding here goes to the author, on the edit sheet (`02-edit.md`), which carries the positions digest.

### Dimension C Score

Final = max(1, 10 - sum of deductions). State: **"Dimension C (Cross-Stream Consistency): X/10"** with sub-check findings.

---

## Step 3b: Score Dimension D (Mechanical Compliance)

These are the checks the Quality Gate performs. The audit does not fix them; it counts and reports, and each is a finding with a severity. Read the QG RESULT block from the orchestrator's handoff if it is present, then verify independently against `draft.md` rather than trusting it. **A disagreement between the QG RESULT block and your own count is itself a HIGH finding.**

### D0: The Measured Voice Rules

**This is the highest-signal block in the audit.** Report each rule below with its number.

The rules as the author received them in the spine:

1. **No em dashes. None.** Not in body prose, not in subheads, not in pull quotes. Use commas, colons, parentheses, or a sentence break. The single exception is the SERIES compound title line (`Your Weekly Series: [Topic] — [Subtitle]`), a title-line convention only. Do not substitute an en dash, double hyphen, or spaced hyphen to pass a check.
2. **Rhythm, not a cap.** Paragraphs vary in length. There is **no maximum**. Every STANDARD and DEEP DIVE story carries at least 2 paragraphs longer than 4 sentences and at least 3 of one sentence. **A story in which more than 80% of paragraphs are 3 sentences or fewer is a defect.**
3. **Antithesis is rationed.** The construction "X is not A. It is B.", "was never A", and "not about A, it is about B" appears **at most once per thousand words**. Count it with a method that catches instances joined by a colon or a dash; a sentence-boundary regex undercounts it.
4. **Argue with the reader.** At least **3 direct questions to the reader** per story. Declarations alone read as generated.
5. **Banned formulas**, none of which may appear: "Here is my argument", "Here is the ... (as a paragraph opener)", "the honest answer", "the honest thing", "the trade-off I will accept up front", "the counterargument I take seriously", "what would have to exist", "which is exactly my point", "read honestly", "that is the machine", "I am not going to pretend", "I am not going to wave at". Watch for near-variants: "the trade-off I will concede early", "I should not pretend" are the same formula wearing a different coat.

**Opening rule.** The **first sentence** carries a first-person observation, a specific scene, or a direct question. The documentary anchor (the dated event, the named company, the published figure) follows within the first 3 paragraphs and never before the voice does.

**Settled rules.** These are settled and are not re-derived from measurement. A future measurement arguing the other way is a conversation to open, not a change to make.

Findings:

- **Em dashes: any occurrence is a BLOCKING finding**, in any emitted file. The single exception is the SERIES compound title line (`Your Weekly Series: [Topic] — [Subtitle]`), a title-line convention only. Report the count and the line numbers. An en dash, double hyphen, or spaced hyphen standing in for one is the same finding.
- **Antithesis** ("X is not A. It is B.", "was never A", "not about A, it is about B"): above 1 per 1,000 words is HIGH. Count by a method that catches em-dash-joined and colon-joined instances; a sentence-boundary regex undercounts.
- **Reader questions:** fewer than 3 is MEDIUM.
- **Paragraph rhythm** (STANDARD, DEEP DIVE): fewer than 2 paragraphs over 4 sentences, or fewer than 3 of one sentence, or more than 80% at 3 sentences or fewer, is MEDIUM each.
- **Opening rule:** first sentence not a first-person observation, a scene, or a direct question is HIGH. Documentary anchor before the voice, or later than paragraph 3, is HIGH. If the same first sentence also fails B1, report `opening: see B1` here and do not score it twice.
- **Banned formulas:** each occurrence MEDIUM, near-variants included (12 formulas listed above). **Add to this list any four-word phrase found in three of the last five drafts** and name it in the finding.

### D1: Paragraph Rhythm
**There is no paragraph cap.** Report the distribution: `M paragraphs; N of one sentence; N over 4 sentences; NN% at 3 or fewer`. A cap produces the uniform short-paragraph texture the rhythm rule exists to prevent. Deduct only against the rhythm minimums in D0; this line is the evidence for them, not a second finding.

### D2: Em Dashes, Every Emitted File
**SHELL UNAVAILABLE on this host.** To find every em dash (U+2014) in every file the run has produced so far, perform the check by reading the text itself, and report the count with the method you used.

**Any hit outside the exception in D0 is a BLOCKING finding.** Name the file and the line. Check for en dash, double hyphen, and spaced hyphen substitutions made to pass a naive grep; those are the same finding. Deduction: -2 per occurrence. Severity: HIGH.

`archive-doc.md` and `publish-checklist.md` do not exist yet when this step runs. The Publish Checklist verification runs D2 and D4 on them; do not report them here as missing.

### D3: Subheader Title Case, Every Surface
`grep -c '^## '` for the `draft.md` denominator, then check every one. **Then check the LinkedIn Native Article and the LinkedIn Newsletter Edition in `social.md`; the LinkedIn Newsletter Edition subheads are bolded standalone lines rather than markdown H2s and do not match that grep at all.** Report `N of M conform` per surface. Reading this check narrowly is how a lowercase `## Related Reading` header and sentence-case LinkedIn Newsletter Edition subheads slip through. Title case rule: first and last words capitalized; articles (a, an, the), coordinating conjunctions (and, but, or, nor, for, yet, so), and short prepositions (at, by, in, of, on, to, up, for) lowercase unless first or last; words after a colon capitalized; all other words, including short verbs (Is, Are, Be, Do) and adverbs (Not, No, So), capitalized. Deduction: -1 per non-conforming header. Severity: MEDIUM.

### D4: US Spelling, Across Every Emitted File
**Spelling: US English, all article types.** -ize not -ise, -or not -our, -er not -re, and single l before a suffix (labeled, modeling, canceled), and `defense`, `offense`, `judgment`, `acknowledgment`, `artifact`, `skeptical`, `program`, `license (noun and verb)`, `monetize`. **Two carve-outs, both mandatory: a direct quotation keeps its source's spelling verbatim and proper nouns are never touched.** Quoting a source accurately means quoting it in its own spelling; changing a quotation's spelling is misquoting it.

Match every word ending -ise/-ised/-ising/-iser/-isation/-isable, subtract the forms that are spelled that way in US English too (surprise, advertise, exercise, franchise, supervise, compromise, enterprise, expertise, comprise, devise, revise, improvise, arise, promise, disguise, merchandise), then check the -our, -re, doubled-consonant, and miscellaneous families. Analyses (as a plural noun) is not a finding. List every form found by name, **with the file it came from**.

**Check every file the run emits, not just `draft.md`:** `research.md`, `archive-scan.md`, `draft.md`, `titles.md`, `images.md`, `tags.md`, `social.md`, `archive-doc.md`, `publish-checklist.md`, and `audit.md`. A check scoped to the draft is how the rule leaks. Of these, `archive-doc.md` and `publish-checklist.md` are written after this step and are checked at the Publish Checklist; check the rest here, including this file. Deduction: -1 per distinct form. Severity: MEDIUM, except in `social.md` and `archive-doc.md`, where it is HIGH, because that copy is pasted out without an editor pass.

### D5: Word Count
Confirm the body is in band for its mode (STANDARD: 1,600 to 1,900 words; DEEP DIVE: 2,400 to 3,200 words). Report the count. **There is no fixed disclosure line in this pipeline; if a draft carries a templated one, that is the finding.** Situational wording about genuinely generated content, in the author's own words, is not a finding. Deduction: -1. Severity: LOW.

### D6: Provenance
**Every figure and named study in the draft must trace to a `[VERIFIED]` claim in `output/<slug>/research.md`.** A draft figure that traces to a `[SECONDARY]` claim is a **BLOCKING** finding, not an advisory one: the orchestrator defines it as a blocking defect. A figure that traces to nothing in `research.md` is HIGH. Report as `N figures checked, N VERIFIED, N SECONDARY, N untraceable`, listing the last two by name.

This check is the executor for the provenance rule: a rule whose violation is defined as a blocking defect needs a step that looks for it. A D6 finding goes to the research step (`01-research.md`), which is told to resolve every SECONDARY figure to VERIFIED or drop it, and to the author for any figure the edit sheet already flagged.

### Dimension D Score
Start at 10, apply deductions, floor at 0. **Report Dimension D separately in the scorecard; do not fold it into A, B or C.** A mechanical failure and a voice failure are different kinds of problem and averaging them hides both.

---

## Step 4: Compute Overall Score

Overall = average of A, B, C, rounded to one decimal place. Dimension D is reported beside it, never averaged in.

State: **"Overall Score: X.X/10"**

---

## Step 5: Compile Prioritized Fix List

Collect every HIGH and MEDIUM severity finding from Steps 1, 2, 3 and 3b (Dimensions A, B, C and D). Discard LOW severity findings (they remain in the dimension breakdown only).

Sort by:
1. BLOCKING findings first
2. Severity (HIGH before MEDIUM)
3. Within severity, by deduction magnitude (largest deduction first)

Cap at 5 entries. If fewer than 5 HIGH+MEDIUM findings exist, the list is shorter. Do not pad. If there are more BLOCKING findings than the cap, list every BLOCKING finding anyway; the cap never hides one.

For each entry, produce the Issue Block defined in Step 6.

If zero HIGH or MEDIUM findings exist, state: `Prioritized Fix List: empty. No HIGH or MEDIUM severity issues identified.`

---

## Step 6: Generate Pipeline-Edit Suggestion Per Issue

For each issue in the fix list, trace it back to the responsible step file and propose an edit.

### Responsibility Map

The article's prose belongs to the author, so most findings in Dimensions A and B are theirs to act on, not a step file's to fix. Route each one to whoever can actually change it.

| Issue type | Goes to |
|---|---|
| Word choice, voice markers, throat-clearing, hedges, transitions, tricolons, sentence rhythm, hook strength, specificity, section-end pull, subhead claim-strength, pull quote count, closing CTA compliance | **the author**, via the edit sheet (`02-edit.md`) |
| Headline alignment, subtitle alignment, headline length, anchor position | `03-titles-seo.md` |
| Hero caption, hero overlay, image style, image palette | `04-images.md` |
| Tag alignment | `05-tags.md` |
| Social post alignment | `06-distribution.md` |
| Standing editorial position contradiction | **the author**, via the edit sheet (`02-edit.md`) |
| D0 voice rules, D1 paragraph rhythm, D5 word count and disclosure | **the author**; `02-edit.md` only if its mechanical pass missed something it was told to correct |
| D2 em dashes, D3 subheader title case, D4 spelling | the step that emitted the file: `research.md` → `01-research.md`; `archive-scan.md` → `01b-archive-scan.md`; `spine.md` → `01c-spine.md`; `draft.md` → `02-edit.md`; `titles.md` → `03-titles-seo.md`; `images.md` → `04-images.md`; `tags.md` → `05-tags.md`; `social.md` → `06-distribution.md`; `audit.md` → `07-audit.md` |
| D6 provenance | `01-research.md`, and the author for anything already flagged on the edit sheet |
| QG RESULT disagreement, surviving `[TITLE PENDING - SEE STEP 03]` placeholder | `00-orchestrator.md` (the quality gate and the title substitution) |
| A missing input | the step that should have written it |

### Confidence Bands

- **HIGH:** Issue clearly maps to a specific rule or absence of a rule in the responsible step file. Propose specific wording for the edit.
- **MEDIUM:** Issue maps to the responsible step file but the precise edit location is judgment-dependent. Propose a directional change with example wording.
- **LOW:** Issue is observable but the systemic fix is unclear. Propose a directional change without specific wording.

### Issue Block Format

```
ISSUE [N] [severity: HIGH, BLOCKING | HIGH | MEDIUM]
  Type: [sub-check ID, e.g., A2 AI-Flavor Words]
  Finding: [specific observation, e.g., "'leverage' appears 4 times in the body"]
  Where: [exact location, e.g., "paragraphs 3, 7, 11, 14"]
  Why it matters: [1 sentence on the reader-experience or pipeline-quality consequence]
  Goes to: [the author (edit sheet), or the step file that produced the packaging]
  Suggested edit:
    Confidence: [HIGH | MEDIUM | LOW]
    [HIGH: specific proposed wording, e.g., "Add 'leverage' to the AI-flavor word avoidance list in 02-edit.md. Proposed line: 'Avoid AI-flavor verbs: leverage, harness, unlock, navigate, delve, embark, foster.'"]
    [MEDIUM: directional change with example, e.g., "Metaphorical journey and landscape framings recur. Worth watching for in the next draft."]
    [LOW: directional change only, e.g., "Openings have trended toward scene-setting. Worth reviewing across the next 3 articles before concluding anything."]
  Dismissible: yes
```

---

## Step 7: Output the Audit Report

Output the full audit report as a single block. This is the artifact the operator reads during editing and that future cross-article tools parse.

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
ARTICLE AUDIT REPORT
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Scored draft.md as of <mtime>, <N> bytes.
Article: [headline / series title]
Article Type: [GENERAL / SERIES]
Article Mode: [STANDARD / DEEP DIVE]
Publication (inferred at Step 2): [YOUR_PUBLICATION / YOUR_SECOND_PUBLICATION / external:<slug> (fallback <home-pub>)]
Audit Date: [YYYY-MM-DD]
Audit File: 07-audit.md
BLOCKING: [none | N: sub-check IDs] (flags on HIGH findings; the run continues)

OVERALL SCORE: X.X/10 (average of A, B and C)

DIMENSION A (Non-AI Writing Indicators): X/10
  A1 to A3 Hygiene sweep: [PASS: throat-clearing N, AI-flavor N over threshold, transitions N | FIRED: expand each that fired on its own line below]
  [A1 Throat-clearing phrases / A2 AI-flavor words / A3 Predictable transitions: full detail, only for a sub-check that fired]
  A4 Tricolon overload: [flagged / not flagged] [count]
  A5 Sentence rhythm variance: std dev [N.N] [pass/fail vs threshold 7]
  A6 Hedge density: [N] per 1000 words [pass/fail vs threshold 5]
  A7 Voice marker count: [N] per 1000 words [pass/fail vs target for publication and type]

DIMENSION B (Reader Engagement Proxies): X/10
  B1 Hook strength: [pass/fail] [reason if fail]
  B2 Specificity density: [N] per 1000 words [pass/fail vs threshold 2]
  B3 Section-end pull: [N of M] sections pull forward
  B4 Subhead claim-strength: [N of M] subheads make claims
  B5 Pull quote candidates: [N] identified [list short ones inline] [pass/fail vs threshold 2]
  B6 Closing CTA compliance: [pass/fail] [quoted sentence if fail]

DIMENSION C (Cross-Stream Consistency): X/10
  C1 Headline ↔ thesis alignment: [aligned / partial / misaligned] [1-line note]
  C2 Subtitle ↔ tension alignment: [aligned / generic / misaligned] [1-line note]
  C3 Tags ↔ content alignment: [N of 5 aligned] [list any misaligned tags]
  C4 Social posts ↔ article alignment: [LinkedIn: aligned/drifted, Bluesky: ..., Mastodon: ..., Reddit: ...]
  C5 Hero caption/overlay ↔ thesis alignment: [aligned / drifted]
  C6 Headline length discipline: [N] chars [within target / within cap / OVER CAP] | anchor at char [N] [pass/fail vs 40]
  C7 Standing position consistency: [consistent / acknowledged reversal of "<position>" / UNACKNOWLEDGED CONTRADICTION of "<position>"]

DIMENSION D (Mechanical Compliance): X/10 (reported separately; not in the overall score)
  QG RESULT agreement: [agrees | DISAGREES on <check> | not available]
  D0 Voice rules: em dashes [N] | antithesis [N.N] per 1,000 | reader questions [N] | rhythm [pass / which minimum failed] | opening [pass/fail/see B1] | banned formulas [N]
  D1 Paragraph rhythm: M paragraphs; N of one sentence; N over 4 sentences; NN% at 3 or fewer
  D2 Em dashes, every emitted file: [N] [file:line list, or 'none']
  D3 Subheader title case: draft.md [N of M] | LinkedIn Native Article [N of M] | LinkedIn Newsletter Edition [N of M]
  D4 US spelling: [N distinct forms] [form (file) list, or 'none']
  D5 Word count: [N] words [in band / out of band vs target] | disclosure: [pass / finding]
  D6 Provenance: N figures checked, N VERIFIED, N SECONDARY, N untraceable [list the last two]

PRIORITIZED FIX LIST
[Issue Blocks per Step 6 format, 0 to 5 entries, BLOCKING first, then severity-sorted]

DISMISSAL LOG
[The operator fills this section during editing. Pre-fill a row for any finding you
 annotated as a probable false positive. Format per dismissal:
  Issue N: dismissed | Reason: [brief reason this was a false positive]
This data is preserved for future cross-article pattern detection.]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

After outputting the audit report: **FILE WRITE UNAVAILABLE on this host.** Output the full content for `output/<slug>/audit.md` as one fenced block headed `SAVE AS output/<slug>/audit.md`, so the operator can save it by hand. Then proceed to Step 8 (Archive Document) and the Publish Checklist. The operator reads `audit.md` during the editing pass.

---

## Roadmap Notes (Future Enhancements)

These are not required now. Capture them so future iterations can address them.

1. **Cross-article habit audit (standalone tool).** A separate command that reads the structured audit reports across the last N articles and identifies recurring habits (for example, "leverage flagged in 6 of 10 articles"), so the author can work on the pattern rather than the instance. Builds on this report's log-friendly output structure. Not a pipeline step; runs on demand.

2. **Audit log file in the archive.** A maintained archive document that each audit run appends to, capturing scores, fix list entries, and dismissals per article. Feeds the standalone cross-article tool above. The dismissal log structure is designed to feed this.

3. **Per-publication scoring calibration.** Multi-publication is live: articles route to Your Publication or Your Second Publication, which carry different editorial expectations. A7 already keys off publication; the other thresholds still use a single standard, and whether they should vary by publication is an open editorial question, deliberately not resolved here. Publication is captured in the report header so the data exists if the answer turns out to be yes.

4. **Audit-informed pipeline adjustments.** Track which pipeline-edit suggestions were accepted vs. dismissed. After enough data, the cross-article tool could surface "your top 3 most-accepted pipeline improvements over the last 20 articles" as a high-signal recommendation.

5. **Severity threshold tuning.** The deduction values are fixed. If patterns emerge where certain sub-checks consistently produce false positives, tune the deduction values or move sub-checks between severity bands.
