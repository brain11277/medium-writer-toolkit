# Corpus, Full Records

One record per published article: the only hand-authored corpus file. `state/corpus.md` and `state/spent-evidence.md` are generated from it. **Do not read this file whole.** Grep it by article ID:

```
grep -A 7 '^### <id>' state/corpus-full.md
```

## Usage

| Concern | Step |
|---|---|
| **Read** | Production Step 1b (Archive Scan) and discovery Step 2 (Archive Gap) pull a record by ID when a candidate looks close to something in `state/corpus.md`. |
| **Write** | The promote step appends one record when an article is live and its row moves into a published table of `state/published-index.md`. The operator may append or correct records by hand. |

**Write discipline: append only, by the promote step.** One record per article, appended in the exact shape below. A record is corrected in place only to fix an error, never to restate history. After any change, regenerate the derived files.

After appending, run `python3 tools/corpus_tools.py lint`, then `python3 tools/corpus_tools.py build --write`. `lint` enforces the contract below and cross-checks `state/published-index.md` in both directions.

## Record contract

Each record is a header line followed by the 6 fields, one per line, in this order and nothing else. (The shape is shown indented here so the linter does not read it as a record; write it flush left.)

    ### <article id> | <YYYY-MM-DD publish date> | <type> | <publication>
    **Title:** <value>
    **Thesis:** <value>
    **Positions:** <value>
    **Retracts:** <value>
    **Links:** <value>
    **Spent:** <value>

- `<type>` is `GENERAL`, `SERIES`. `<publication>` is `YOUR_PUBLICATION`, `YOUR_SECOND_PUBLICATION`, or the external target as `external:<slug>`. Neither contains a space.
- **Title:** the live display title as it appears on the article page. Append `(drift)` only when it differs from the published-index title in a real way.
- **Thesis:** one sentence, at most 25 words, ending in a period, and falsifiable. What the article **argues**, not what it covers: a thesis that opens "explores", "covers" or "discusses" fails the contract. This line alone goes into the scan index, so it has to carry the argument on its own.
- **Positions:** the standing claims it commits the author to, semicolon-separated, up to 8. Claims, not topics. If it takes none: `none (explainer)`.
- **Retracts:** any earlier position of the author's that this piece reverses, corrects or re-scopes, with what it replaced. Colliding with an abandoned position is a different situation from colliding with a live one. If none: `none`.
- **Links:** the articles the author connects this one to, from its related-reading block and in-body cross-links, by title or ID. If none: `none`.
- **Spent:** named sources, studies, people, companies and the **actual figures** used as evidence, semicolon-separated. This becomes the do-not-re-spend list, so a named study with its figure is the useful form, not "a study". If none: `none`.

## Rules

- **The thesis carries the whole file.** Do not editorialize, rate quality or summarize the introduction. The 6 fields, nothing else.
- **Extract, write, and discard the article text immediately.** Append every few articles during a bulk capture, so a failure loses at most a few.
- **If the article will not load** or returns a stub with no body, write `**Thesis:** UNREADABLE: <reason>` and move on. Retry once, never twice. Never guess a thesis from the title.
- **Verify you have the right article before extracting.** The returned page's URL must contain the requested ID, or its display title must be recognizably the published-index title. If neither holds, fetch again with a longer wait; if it still mismatches, record `UNREADABLE: the fetch returned a different article`. A correct-looking record against the wrong ID is silent corruption.
- **Keep the index date** in the header when the page's byline disagrees, and report the discrepancy.

---

## Records

