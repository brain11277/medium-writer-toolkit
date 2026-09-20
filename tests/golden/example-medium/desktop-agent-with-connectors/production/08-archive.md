# Step 8: DocGen (Archive Document Assembly)

**Spelling note:** this file's own prose uses US English on purpose. The step files are what the model reads before it writes, so a spelling that sits in an instruction becomes the same spelling in the output.

## Purpose

Assemble a single archive document holding the completed article and its production outputs, stored in the archive folder Example Articles (`example-archive-folder-id`) in Google Drive. This creates a durable, human-readable record of each finished pipeline run in one place.

This step runs **last**, after the Step 7 audit report has been output. It reads the final outputs of earlier steps as they exist at run completion. It never halts a full run and never modifies any prior step's output. (A resume from this step alone is the one case that stops, and only to name a missing input: see **Resume**.)

---

## Inputs

Read these from `output/<slug>/` at run completion:

- `draft.md`: the article body
- `titles.md`: Step 3 output
- `images.md`: Step 4 output
- `tags.md`: Step 5 output
- `social.md`: Step 6 output

Step 8 reads nothing else. `state/published-index.md` is **not** an input to this step. The draft arrives from Step 2 with live `https://medium.com/p/<article-id>` URLs already in place, so there is nothing here to look up; this step verifies links, it does not resolve them (see **Cross-Link Verification** below).

These files are the final post-QC versions by construction. Do not reconstruct any of them from the conversation.

- **Article body** (`draft.md`): final post-QC article from Step 2, including its final title from Step 3 as the document H1
- **Step 3: Titles** (`titles.md`): final headline or series title, Medium subtitle, SEO title, SEO description, and the concreteness and anchor fields
- **Step 4: Images** (`images.md`): final hero image brief, image prompt (verbatim), chosen style and chosen palette, overlay text (chosen and alternate), caption, alt text, and any approved inline image block
- **Step 5: Tags** (`tags.md`): final 5 tags in priority order
- **Step 6: Social** (`social.md`): final 4 winner posts (LinkedIn, Bluesky, Mastodon, Reddit), publishing sequence, and the LinkedIn Native Article (GENERAL) or the LinkedIn Newsletter Edition (SERIES)

**Explicitly excluded from the document:** Step 1 (Research) and Step 7 (Audit).

---

## Destination

**Archive folder:** `example-archive-folder-id` (Example Articles, owned by you@example.com and shared with the connected Google Drive account)

Create the document as a native Google Drive document inside this folder.

Creating the archive document is a write to Google Drive, and this step can move a file to the trash. Run this step under a permission mode that asks before each tool call.

---

## Document Name

Use the **final main title verbatim** as the document name.

- For GENERAL: the final Medium headline.
- For SERIES: the full compound title `Your Weekly Series: [Topic] — [Subtitle]`. The title-only dash in the compound format is retained here; this is the one sanctioned exception to the em dash rule and applies to the title field only.

**One document per article. The archive document is the final product, not a version history.** The new document carries no version suffix. Titles in the archive folder Example Articles (`example-archive-folder-id`) in Google Drive are the article's title and nothing else, so the archive reads as a list of articles rather than a list of attempts. Nothing is lost by this: the run folder's local copy is always written and is the durable copy, and Google Drive's trash keeps a trashed file recoverable for 30 days.

**The document header identifies the article, so later matches are never title-only.** Directly under the H1, the document carries two lines: `Run slug: <slug>` (the run folder's slug) and `Article ID: <id>` (12 hexadecimal characters, from the canonical URL `https://medium.com/p/<article-id>`), which reads `Article ID: NONE` until the article is published. Titles change on a retitle and two articles can share one, so any later step that needs to know whether a document belongs to this article matches on these two lines first.

Before creating the document, search the archive folder Example Articles (`example-archive-folder-id`) in Google Drive for an existing document for this article with the document-store connector's search tool. Scope every query with the parent filter:

```
parentId = 'example-archive-folder-id'
```

The `'example-archive-folder-id' in parents` form is not supported by this store and returns no results. This syntax is correct; do not change it back.

Match in this order, and run both before deciding:

1. **Run slug or article ID.** `parentId = 'example-archive-folder-id' and fullText contains 'Run slug: <slug>'`, and once the article is published, `parentId = 'example-archive-folder-id' and fullText contains 'Article ID: <id>'`. A hit here is a **slug or ID match**: the same article by construction.
2. **Title.** `parentId = 'example-archive-folder-id' and title contains '<final title>'`, also matching the title with a ` (vN)` suffix or a `SUPERSEDED` prefix, because older documents may carry those forms. Title search is more reliable than full-text search when the title is known.

A title hit is a candidate, not a confirmation. Read each candidate's header with the document-store connector's read tool: if its `Run slug:` or `Article ID:` line names this article, it is a **slug or ID match**; if it names a different article, it is a different article and this step never touches it; if it has no such lines (a document from before the header existed), it is a **title match only**.

Page size is ignored on keyword searches and caps near 5 results per page; follow nextPageToken or the sweep is silently truncated. Follow `nextPageToken` until it is empty before concluding that nothing matched.

- **No existing document:** create it with the final title, verbatim. Done.
- **An existing document for this article:** create the new document with the same final title (no suffix), run **Post-Write Verification** on it, and only after it passes, handle the predecessor as **Predecessor Handling** below says.
- **More than one existing document:** the same, once. Handle each predecessor individually after the one new document passes verification.

**Order matters and is not negotiable.** Create, verify, then handle the predecessor. Never touch a predecessor first. If verification fails, the old document is still there and the run has lost nothing: report the failure and leave both documents in place for manual review.

**Scope fence.** Predecessor handling applies only to a document in the archive folder Example Articles (`example-archive-folder-id`) in Google Drive that this step has just replaced with a verified document for the same article. It is never used to resolve a title collision between two different articles, never used to tidy the archive generally, and never used on anything this step did not create a verified replacement for.

### Predecessor Handling

**The operator decides each trash.** After the new document passes verification, ask once per predecessor, naming it by title, identifier, creation date and match type (**slug or ID match** or **title match only**): `Trash <title> (<id>)? Reply yes or no.` Only a reply of `yes` trashes that document; any other reply, or none, keeps it. **If no one is present to answer (an unattended run), do not wait:** keep every predecessor, report it as `RETAINED <id>, awaiting operator`, and add one line per predecessor to the `NEEDS YOU` section of `run-status.md`: `NEEDS YOU: archive predecessor <id> (<title>) retained for <slug>; trash it by hand or re-run this step attended.`

Trash with the document-store connector's trash tool: trash, never permanent delete. Google Drive keeps a trashed file recoverable for 30 days. Trashing is the one destructive call in this pipeline, and the scope fence above bounds it.

---

## Document Structure

Assemble the document in this exact order. Each numbered section label is a navigable heading (Heading 1), so the document outline works as a table of contents. The article's own H2 subheaders become Heading 2 headings where they map cleanly; step-output blocks below the article render as clean formatted text under their section heading.

1. **Article**
   - The final title as the document H1.
   - A header block directly under the H1:
     - `Publication (inferred):` naming the target publication (YOUR_PUBLICATION | YOUR_SECOND_PUBLICATION | external:<slug> (fallback <home-pub>)). The value is consumed from Step 2's inference, not from a run input, and is never queried. This is metadata recorded for later analysis only. Publication never routes the archive destination and never affects the naming logic; both stay keyed off Article Type alone. For an EXTERNAL-routed article, record the full `external:<slug> (fallback <home-pub>)` form; the fallback home publication is the one this header is filed under.
     - `Run slug: <slug>`
     - `Article ID: NONE` (the article is not published yet; a later run that archives the published article writes the real ID)
   - The Medium subtitle beneath it (if the article has one).
   - The full article body verbatim. Any disclosure it carries is the article's own situational wording, reproduced as it stands in `draft.md`; add none. `{MEDIUM_URL}` and `{FRIEND_LINK}` placeholders are left intact in both copies; they are resolved manually at publish time.
   - Cross-links arrive as live `https://medium.com/p/<article-id>` URLs and are reproduced verbatim in both copies; this step rewrites no links, per **Cross-Link Verification** below.

2. **Step 3: Titles**
   - Final headline or compound series title, Medium subtitle, SEO title, SEO description, and the concreteness and anchor and swap-candidate fields as produced by Step 3.

3. **Step 4: Images**
   - Chosen style (code and name), chosen palette (code and name), style token, hero image prompt verbatim, overlay text (chosen and alternate), caption, alt text, and any approved inline image block.

4. **Step 5: Tags**
   - Final 5 tags in priority order.

5. **Step 6: Social**
   - The 4 winner posts (LinkedIn, Bluesky, Mastodon, Reddit) verbatim, the publishing sequence, and the LinkedIn Native Article (GENERAL) or the LinkedIn Newsletter Edition (SERIES) verbatim.

6. **Cross-Link Index**
   - The CROSS-LINK INDEX block from the writer output, retained verbatim in content for traceability, **rendered one entry per line** (it collapses onto a single line otherwise, for the reason given in the Pre-Write Formatting Transform).

7. **Unresolved cross-links**: present only if the writer's CROSS-LINK INDEX block carries a non-empty `Unresolved cross-links` list. Reproduce that list verbatim; this step does not generate it. See **Cross-Link Verification** below.

Place a clear section break between the article and each step block so the boundaries are unambiguous.

**House style note:** this step reproduces prior outputs verbatim; it does not rewrite them. The zero-em-dash rule is enforced upstream in Steps 2 through 6, so no em dashes should be present in the reproduced prose. Do not introduce any.

---

## Pre-Write Formatting Transform

**This transform runs after assembly and before the Google Drive create. It is mandatory.**

There are two copies of the assembled document and they are not the same file:

1. **The local copy.** The assembled markdown is written to the run folder **verbatim and unchanged**. That file is the source of truth and keeps its single-newline formatting and its pipe tables. Nothing in this section modifies it.
2. **The archive copy.** A **separate, transformed** copy is what gets written to Google Drive. Apply the transforms below to that copy only.

**The archive copy is an upload payload, not a second local file.** Do not write a transformed copy into the run folder under any name: it is near-duplicate content that differs from the local copy only by inserted blank lines. If a transformed copy must exist on disk for a retry, write it to a scratch path outside the run folder and do not leave it there.

**The newline transform.** Inside the Step 3: Titles, Step 4: Images, Step 5: Tags, and Step 6: Social sections, every hard line break becomes a paragraph break: insert a blank line between consecutive non-empty lines. Article prose in Section 1 is **not** transformed: it is already paragraph-separated, and transforming it would double-space it.

**Reason, stated so nobody "simplifies" it later:** a single newline is a soft wrap in markdown and the Google Drive conversion honors that, so labeled fields collapse into run-on paragraphs.

**The archive copy carries no pipe tables.** In the archive copy only, convert every markdown pipe table before upload: labeled lists; tables wider than three columns become a fixed-width fenced block. A labeled list is one record per paragraph, `Label: value` pairs separated by ` | ` (for example `1. <tag> | <classification> | <rationale>`). Content inside a fence is passed through verbatim and is immune to the converter. **The local copy keeps its pipe tables unchanged.**

**Why.** The newline transform inserts a blank line between a table's header row and its `|---|` delimiter row, and a pipe table requires those two adjacent. Once separated, the converter synthesizes an empty header, renders the orphaned delimiter as visible content, and demotes the real header into a body row, where its `**bold**` is no longer parsed and escapes to literal `\*\*`. Rules that edit cell *content* cannot fix damage to table *structure*; labeled lists are the approach that has been run and verified. The narrower fix (excluding runs of `|`-leading lines from the newline transform) has not been run in production and is not adopted here.

### Fenced Blocks for Copy-Paste Content

The actual paste-ready payloads must survive exactly. In the archive copy, wrap each of the following in a fenced code block so line structure is preserved verbatim and the operator can select and copy cleanly:

- each social post body: LinkedIn, Bluesky, Mastodon, Reddit
- the image prompt
- the overlay text
- the caption
- the alt text

Keep the labels (`PLATFORM: LinkedIn`, `CAPTION`, `ALT TEXT`, and so on) as **normal text ABOVE each fence, not inside it**.

### Cross-Link Verification

The draft arrives from Step 2 with live `https://medium.com/p/<article-id>` URLs already in place. **This step does not rewrite links.** There is no resolution step here and no lookup against `state/published-index.md`; Step 2 did that work at write time. Both copies carry the same live URLs.

Verify, in the assembled document:

1. The string `{ARCHIVE_LINK:` does not occur anywhere. A surviving placeholder means Step 2 emitted one it should not have.
2. The string `about:blank` does not occur anywhere.

Either one is a **defect**. Report it in the confirmation output, name the offending link text, and do not silently pass. This step does not repair the link itself; it names it for manual fix.

Carry the CROSS-LINK INDEX block through to the archive copy for traceability, **rendered one entry per line**, including its `Unresolved cross-links` list if that list is non-empty. An entry under `Unresolved cross-links` is Step 2 reporting an article it could not match; it is expected on some runs and is not a defect of this step.

---

## Output Behavior

**The assembled document is always written to `output/<slug>/archive-doc.md`,** whether or not the archive create succeeds. This write is not conditional and is not a fallback. The archive document is the shareable archive copy; the local file is the durable one.

Create the document as a native Google Drive document inside the archive folder Example Articles (`example-archive-folder-id`) in Google Drive with the document-store connector's create tool. Its sections use the store's native headings (Heading 1 for each section label). Create calls fail above about 480KB: if the payload is larger, do not attempt the create; keep the local copy and report the size.

On success, output this confirmation block:

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
STEP 8: DOCGEN
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Archive document created.
Title: [document name, which is the article title with no version suffix]
Folder: Example Articles (example-archive-folder-id)
URL: [https://docs.google.com/document/d/<file id>/edit]
Local copy: output/<slug>/archive-doc.md
Sections: Article, Step 3 (Titles), Step 4 (Images), Step 5 (Tags), Step 6 (Social), Cross-Link Index, Unresolved cross-links (when present)
Predecessor: [none | trashed <id>, after verification passed | RETAINED <id>, verification failed | RETAINED <id>, operator declined | RETAINED <id>, awaiting operator]
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Run **Post-Write Verification** before emitting this block, then proceed to the Publish Checklist.

**Failure fallback.** If the create call fails (for example, an auth or consent error such as "No approval received"): do not halt and do not lose the assembled content. Instead:

1. Confirm the fully assembled document is present in the run folder (it is written unconditionally; write it now if the failure occurred before that write).
2. Offer it to the operator: as a download where the host supports one, otherwise as one fenced block.
3. Output a short notice that the archive create failed, the content is held locally, and the likely fix: writes fail while reads succeed; fix with a full connector disconnect and reconnect, not a toggle. Then re-run this step with "Resume pipeline from Step 8".

A failed create means there is no replacement, so no predecessor is touched and the existing document stands.

The pipeline is otherwise complete at this point; an archive failure does not invalidate any earlier output.

---

## Post-Write Verification

After the create succeeds, re-read the created document with the document-store connector's read tool and confirm every check below:

- **(a)** In the Step 6 social section, each `PLATFORM:` label sits on its own line.
- **(b)** Cross-links are live: every cross-link in the article body is a `https://medium.com/p/<article-id>` URL, and the document contains **zero** occurrences of `about:blank` and **zero** occurrences of `{ARCHIVE_LINK:`. On a failure, name the offending link text.
- **(c)** No line in the archive copy consists only of dashes, colons and pipes; no literal `\*\*` appears anywhere; and the tag section and the publishing-sequence section each open on a line carrying real labels. This checks the structure the table conversion produces, not a header row the tags step never emits.

If any check fails, **report it** in the confirmation output, naming which check failed. Do not silently succeed. A failed verification does not delete or replace the created document; it stays, and the failure is reported for manual review.

**Verification gates predecessor handling.** A predecessor is handled only after every check above passes on the new document. If any check fails, the predecessor stays where it is and the confirmation output says so explicitly, naming both document identifiers so the operator can compare them.

Note: the folder-search syntax `parentId = 'example-archive-folder-id'` is correct and must not be changed back to the unsupported form.

---

## Resume

"Resume pipeline from Step 8" re-runs this step alone, drawing the final article and the Step 3 through 6 outputs from `output/<slug>/` on disk. It does not re-run or regenerate any earlier step.

If a required file is missing from `output/<slug>/`, stop and name the missing file. Do not reconstruct it. This is the only stop in this step: in a full run it never halts.
