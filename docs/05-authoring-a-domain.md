# Authoring a domain

A domain describes a subject area, separately from the platform you publish it on. Start
from `domains/_template.yaml` and read `domains/agile-ai.yaml` as a worked example. The
structure is deliberately subject-neutral: nothing in it is specific to that example.

## What goes here

- **`concreteness_anchors`**: the named things that make a topic concrete in this field
  (ceremonies and roles for Agile; APIs, protocols and error classes for developer tools).
  The topic concreteness gate renders one line per category, however many you define, and
  the writer's anchor-density rule uses `anchor_types_that_count` and `does_not_count`.
- **`tag_pools`**: broad and niche tag groups, exclusions (with conditional exclusions in
  `excluded_when`), and boundary tags. Leave it empty if your platform has no tags.
- **`displacement_watchlist`**: the voices whose recent work on your angle would crowd
  yours out. **Fill this in yourself.** A watchlist chosen by someone else measures the
  wrong displacement; the contrast example ships it empty on purpose.
- **`adjacencies`** and **`rotation_aperture`**: neighboring areas discovery may explore,
  the cap per run, and how the topic tilts the default rotation.
- **`search_anchor_exemplars`**: what counts as a term people actually search for.
- **`image_cliches`**: visual clichés to avoid, per sub-area.
- **`saturation_layers`**: how to tell a crowded surface from shallow coverage (for
  example, many promotional posts and no hands-on write-ups is underserved, not saturated).
- **`citation_sources`**, **`social_examples`**, **`examples`**: the illustrations prompts
  use. Replace them with examples from your field; do not name private individuals.

## What does not go here

Your own coined terms, frameworks and series names are identity (`identity.coined_terms`),
not domain: the domain may be shared by other writers in the same field. Numbers from your
own analytics belong in your profile's `empirical:` block.
