# Authoring a platform

A platform file describes a service as it is for anyone who uses it. It is shared by every
profile that publishes there, so it holds no operator data and no numbers from anyone's
analytics. Start from `platforms/_template.yaml`.

## Kinds

- `publishing`: where the article lives (fields, tags, media, URLs, paywall, curation).
- `social`: where it is shared (`post` limits, hashtags, threads, link handling, and
  long-form `surfaces` such as native articles or newsletters).
- `archive`: where published articles are kept for the archive scan (`query` syntax and
  pagination, `format` conversion on write, `trash` semantics, `connector` quirks).

## Features drive the templates

Templates never check which platform they are on. They check `features`. If your platform
has no tags, set `features.tags: false`, leave the tags step out of your profile, and every
tag reference disappears. If it has an email subject line, set
`features.email_subject_field: true` and fill `fields.headline.doubles_as`. Flags the
templates read: `tags`, `tag_count`, `subtitle_field`, `seo_fields`, `cover_image`,
`inline_images`, `paywall`, `share_token`, `curation_program`, `publication_submission`,
`email_to_followers`, `post_publish_edit`, `slug_stable_on_retitle`,
`native_subscribe_unit`, `email_subject_field`, `preheader_field`, `sections`.

`terminology` holds the platform's own words for its concepts ("friend link", "Boost"), so
rendered prose uses them without the template naming the platform.

## Every claim needs a citation

```yaml
citations:
  - claim: "Post settings include an SEO title and SEO description"
    keys: [features.seo_fields, fields.seo_title]
    source: "https://<first-party help page>"
    verified_on: "2026-09-19"
    confidence: high          # high requires a first-party source
    status: verified
```

- `confidence: high` needs a first-party source: help center, official changelog,
  published policy.
- A value with no provenance gets `source: "unverified, one writer's observation"`, `confidence: low` (or
  `low` for algorithmic behaviour) and `status: needs-verification`.
- Never invent a URL. `needs-verification` is an honest answer; a fabricated source is not.

`python build.py docs` regenerates `docs/09-citations.md` from every platform file. Honesty
cuts both ways: while building the Substack file, the help center showed it does have SEO
title and description fields, contrary to what had been assumed, so the file says so.
