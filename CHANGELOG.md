# Changelog

## Unreleased

First release in preparation. Nothing published yet.

### The shape of it

Renders three pipelines as plain markdown any capable AI assistant can run:

- **Production.** Research a topic, check it against your archive, and produce a spine: a
  thesis, an outline where every section carries a claim and the evidence available for it,
  and a list of what only you can supply. The run then stops. You write the article. On
  resume it corrects what has one right answer, hands you a numbered sheet for everything
  else, and produces the title and SEO fields, the image plan, tags, social copy, an audit
  and an archive document.
- **Discovery.** Decide whether a topic is worth writing before you spend a day on it.
- **Remediation.** Bring an already-published piece up to current practice without
  rewriting it.

**The assistant never writes the article.** That is enforced by a lint over templates, docs,
tests and rendered output, not just asserted in a readme. One documented exception: the
long-form LinkedIn editions are assistant-written and publish under your byline on that
platform. The distribution step says so in its own output and tells you to read them first.

### Configuration

Four axes plus identity: platform, domain, profile, host. Medium ships as the publishing
platform, with LinkedIn, Bluesky, Mastodon and Reddit as distribution channels and a
document store or a local directory as the archive. Five hosts, from a chat window with no
tools to a desktop agent with files, a shell, connectors and a browser. Every capability a
step uses has a manual fallback, so the whole pipeline runs by copy and paste.

### Known limits

- Most platform claims are unverified: one writer's observations, not documented facts.
  `docs/09-citations.md` marks every one. Check before relying on a number.
- Every value in the example profile's `empirical:` block is an example, marked `asserted`,
  and no template applies an asserted value as evidence. `docs/07-state-files.md` explains
  how to measure your own.
- The example domain is one subject area. Adding another means writing a domain file.
