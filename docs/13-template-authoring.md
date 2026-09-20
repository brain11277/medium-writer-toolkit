# Template authoring contract

How a source prompt file becomes a template in `templates/`. It is written for anyone
porting or editing a template, human or AI agent. The rules come from the build prompt and
the decision log; where they differ, the decision log wins.

## What a template must do

A template renders a plain markdown instruction document that a person can paste into any
capable AI assistant. Someone who knows the source file must recognize the rendered output:
the same sections in the same order, the same headers, rule lines, emoji markers and output
block formats. Only values, capability paths and retired text change.

## The rules

1. **One source file, one template.** Do not merge or split steps. Keep section order,
   headers, ASCII rule lines (use `m.rule()` and `m.thin_rule()`), emoji markers and block
   formats.

2. **Replace values, not structure.** A number, a list, a name, a platform limit or a
   threshold comes from config. The sentence around it stays. If a value you need does not
   exist yet, add it to config (rule 16), never type it into the template.

3. **Lists render from config.** Anchor categories, tag pools, watchlists, pools, cliché
   lists: `{% for %}` over config. Never hard-code a count in prose; derive it
   (`{{ domain.concreteness_anchors.categories | length }}`).

4. **Feature flags, never platform names.** Prose that depends on a platform capability is
   gated on `platform.features.*`; prose that depends on an optional pipeline feature is
   gated on `profile.features.*`. Never branch on `platform.id`, `archive.id`, a channel id,
   or a quoted platform name. The lint fails on it. Name platforms in prose with
   `platform.display_name`, `channel.display_name`, and their concepts with
   `platform.terminology.*` (for example the share token is `{{ platform.terminology.share_token }}`,
   not a literal).

5. **Capability paths are explicit and always have a fallback.** Anywhere a step calls a
   tool:

   ```
   {% if host.capabilities.archive_search %}
   ...the tool path, naming the tool with m.tool("archive_search", "your document-store search tool")...
   {% else %}
   {{ fb.archive_search("find prior articles on this topic") }}
   {% endif %}
   ```

   The lint fails on a capability `if` without an `else`. The fallback macros live in
   `partials/capability-fallback.md.j2`; write a custom fallback inline only when none fits,
   and make it something a person can do by pasting.

6. **Identity never appears as a literal.** Use `identity.*` and the macros: `m.needs()`
   for the unattended log label, `m.operator()` for the operator, `identity.publications`,
   `identity.series[0]`. No real person is ever named; say "the operator" or "the author".
   The assistant is "the assistant", never a product name.

7. **The assistant edits; it never writes the article.** A template may ask for research, an
   outline, an evidence map, a mechanical correction or a review. It may never ask for the
   prose of the article itself. When a rule needs a change the assistant is not allowed to
   make, render it as an item for the author instead. `kit/vocabulary.txt` holds the phrases
   the lint rejects, and `build.py lint` fails on them.

8. **Every operator option renders every choice.** Where a decision is an option, put each
   choice behind `{% if <key> == "<choice>" %}` so the profile's setting drives the text.
   Where it is fixed, render the fixed rule and say nothing about the alternatives.

9. **Rules survive, incident history does not** (ADR-031). Keep every rule, threshold, gate,
   check and output block. Reduce each dated incident narrative to at most one generic
   sentence of why. No dates from the author's history, no counts from the author's corpus,
   no names of past run folders. An empirical number appears only from `profile.empirical`
   and only when its `status` is `measured`.

10. **No em dashes in template text.** Use a colon, a comma, parentheses or a sentence
    break. A header that joined a step number and name with a dash becomes
    `STEP [N]: [NAME]`. The only em dash that
    may reach output is the series separator from identity (ADR-024).

11. **Series prose is conditional.** Anything specific to the series article type sits
    inside `{% if profile.features.series %}`, uses `m.type_token("SERIES")` for its token
    and `identity.series[0]` for its name, prefix, separator and tagline. A profile with no
    series must render with no dangling series references.

12. **Modes and types come from config.** `profile.modes` (use `.label` in prose),
    `profile.article_types`, `m.type_tokens()`, `m.mode_tokens()`, `m.words("STANDARD")`.

13. **Paths come from `profile.paths`.** A run folder is
    `{{ profile.paths.output }}YYYY-MM-DD-<slug>/`; inside a step, a run file is
    `{{ m.run_file("draft.md") }}`; a state file is `{{ m.state("rotation-log.md") }}`.

14. **Publications and routing.** Publication tokens come from `m.pub_tokens()`, which
    includes the EXTERNAL form when `profile.features.external_routing` is on (ADR-013).

15. **Shared partials.** Import at the top:

    ```
    {% import "partials/_macros.md.j2" as m with context %}
    {% import "partials/capability-fallback.md.j2" as fb with context %}
    {% import "partials/voice-rules.md.j2" as v with context %}
    {% import "partials/gate-block.md.j2" as g with context %}
    ```

    Includes: `partials/provenance.md.j2`, `partials/run-status.md.j2`,
    `partials/step-lookup.md.j2` (set `pipeline_name` first),
    `partials/decisions-in-effect.md.j2`. Change a shared partial only when every template
    that uses it still renders; otherwise add a new macro.

16. **New config goes in fragments.** While several people or agents port templates at
    once, each writes new config only into fragment files named for its step:

    - `profiles/example-medium.d/<step>.yaml`
    - `domains/agile-ai.d/<step>.yaml`
    - `platforms/<id>.d/<step>.yaml`
    - `identity.example.d/<step>.yaml`

    The loader deep-merges fragments and fails if two places set one key to different
    values. Put new profile keys under an existing top-level area (`voice`, `gates`,
    `titles`, `images`, `tags`, `distribution`, `audit`, `archive`, `discovery`, ...) or
    under `steps.<step>`; new domain keys under an existing area or `steps.<step>`. Never
    edit a schema, a partial, or another step's fragment.

17. **Whitespace.** `trim_blocks` and `lstrip_blocks` are on. Read the rendered output and
    fix stray blank lines and joined lines; the output is read by a person.

## Checking your work

```
.venv/bin/python build.py preview --template production/02-edit.md.j2
.venv/bin/python build.py preview --template production/02-edit.md.j2 --host generic-chat
.venv/bin/python build.py validate
```

Preview renders against the example profile; `--host` switches the capability set.
Render against at least `desktop-agent-with-connectors` and `generic-chat`. Then scan the
rendered text for: `{{`, `{%`, `TODO(`, an em dash outside the series title line, and any
literal that should have come from config.
