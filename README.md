# medium-writer-toolkit

The article is yours to write. The toolkit does everything around it.

It renders plain markdown instructions that any capable AI assistant can run: research a
topic and hand you a spine to write from, then edit what you wrote, and handle titles and
SEO, images, tags, distribution, the audit and the archive. It also renders a topic
discovery pipeline and a remediation pipeline for pieces already published.

**The assistant never writes the article.** That is a design constraint, not a default, and
a lint enforces it across the templates, the docs and the rendered output. Medium's AI
content policy requires disclosure for AI-generated prose and limits undisclosed AI writing
to network-only distribution, while exempting research, outlining and fact, spelling and
grammar checking. A human-written draft with AI research before it and mechanical editing
after it sits on the safe side of that line.

**One exception, stated here rather than buried.** "The article" means the piece you publish
on Medium. The assistant does write the packaging around it: titles, tags, captions, social
posts, and the long-form LinkedIn editions, which run to several hundred words and go out
under your name on that platform. The distribution step says so in its own output and tells
you to read that copy before posting. If you want none of your byline written for you, drop
the long-form editions from your profile and keep the short social posts.

What is specific to one subject area, one person or one AI tool lives in configuration.
Point the pipelines at a different topic or assistant by editing YAML, not by rewriting
prompts.

**The shipped profile is a worked example, not anyone's live configuration.** Its numbers
are starting points to replace with your own; see `docs/07-state-files.md`.

## Start without installing anything

The pipelines are markdown. A ready-to-use set is committed under `rendered/`, one per kind
of AI tool:

| Folder | For |
|---|---|
| `rendered/generic-chat/` | any chat window, no tools at all: everything is copy and paste |
| `rendered/assistant-with-files/` | an assistant that can read and write files |
| `rendered/coding-agent/` | an agent with files, a shell and web access |

Open that folder's `RUNBOOK.md` and follow it. Nothing to install, and nothing is sent
anywhere. Those renders use the example profile, so the voice rules and pools are someone
else's; `SETUP-PROMPT.md` in the same folder walks you through making them yours.

## Building your own

```
pip install -r requirements.txt
python build.py --profile example-medium
```

Open `dist/example-medium/<host>/RUNBOOK.md`. Full walkthrough: `docs/02-quickstart.md`.

## The config model

```
                 identity.local.yaml  (you: names, publications, IDs; never committed)
                          │
 platforms/<id>.yaml ─┐   │   ┌─ domains/<id>.yaml
 (Medium, LinkedIn,   │   │   │  (the subject area: what makes a
  Bluesky, a Drive    │   │   │   topic concrete, tags, clichés,
  folder: limits,     ▼   ▼   ▼   voices to watch)
  features, cited)  profiles/<id>.yaml ◄── your choices: steps, features,
                          │                voice, options, pools, cadence,
 hosts/<id>.yaml ─────────┤                numbers from your own stats
 (what your AI tool       │
  can do)                 ▼
              templates/ ──► build.py ──► dist/<profile>/<host>/
                                           production/  discovery/  remediation/
                                           RUNBOOK  INVOCATION  SETUP-PROMPT
                                           state-template/  tools/
```

Four axes plus identity: **platform** (true of a service for anyone), **domain** (true of a
subject for anyone), **profile** (your configuration), **host** (what your AI tool can do).
See `docs/01-concepts.md`.

## Running it in a tool with no connectors

Build for the `generic-chat` host:

```
python build.py --profile example-medium --host generic-chat
```

Every capability is off, so every step renders its manual path: where a tool would search
your archive or write a file, the step asks you to paste the archive index or save the block
it outputs. The same pipeline, run by hand. `docs/06-host-capabilities.md` lists every
capability and its fallback.

## Commands

| Command | Does |
|---|---|
| `python build.py --profile <id> [--host <id>]` | validate and render one profile |
| `python build.py build --all` | render every profile for every host |
| `python build.py lint` | render everything, then check for leftover template syntax, identity leaks, platform names in logic, missing fallbacks, dangling references, unused config, and em dashes |
| `python build.py validate` | schema-check every config file |
| `python build.py list` | list profiles, platforms, domains, hosts |
| `python build.py preview --template <path>` | render one template (for authors) |
| `python build.py docs` | regenerate the citations and decision-point docs |
| `python build.py rendered` | rebuild the committed renders under `rendered/` |
| `make test` | run the test suite |
| `make release-check` | everything that must pass before publishing |

## Docs

| | |
|---|---|
| `docs/01-concepts.md` | vocabulary |
| `docs/02-quickstart.md` | clone to running pipeline |
| `docs/03-authoring-a-profile.md` | making it yours |
| `docs/04-authoring-a-platform.md`, `05-authoring-a-domain.md` | adding a platform or subject |
| `docs/06-host-capabilities.md` | what each tool capability is for, and its fallback |
| `docs/07-state-files.md` | the files that carry memory between runs, and how to measure your own thresholds |
| `docs/09-citations.md` | every platform claim, its source and confidence (generated) |
| `docs/10-decisions.md` | architecture decisions |
| `docs/12-operator-decision-points.md` | every option you choose, with trade-offs (generated) |
| `docs/13-template-authoring.md` | rules for editing templates |

## About the platform claims

Most platform facts in `platforms/` are marked `needs-verification`. They are one writer's
observations with no published source, kept because they are a better starting point than
nothing. Claims marked `high` confidence cite a first-party help page. Claims about
algorithmic behaviour are working assumptions, not facts. Check `docs/09-citations.md`
before relying on a number, and replace the numbers with your own once you have them.

## License

Source-available under the Business Source License 1.1, not open source. Writing with it
and earning from what you write is expressly permitted, including through Medium's Partner
Program, and everything you write with it is yours. Offering the toolkit itself to others
as a product or service needs a commercial license. See LICENSE.md and
COMMERCIAL-LICENSE.md. Each version converts to Apache 2.0 on its Change Date.
