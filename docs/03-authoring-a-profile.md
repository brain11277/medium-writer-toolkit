# Authoring a profile

A profile is your configuration of one publication. It is the file you edit to make the
toolkit yours. Start from `profiles/_template.yaml` and read `profiles/example-medium.yaml`
as a worked example of every option filled in.

The fastest route is to let an AI assistant interview you: build any example once, then
paste the rendered `SETUP-PROMPT.md` into your assistant. It walks you through every option
below, explains each trade-off, and writes the YAML.

## The four references

```yaml
platform: medium                    # platforms/<id>.yaml, kind: publishing
distribution_channels: [linkedin]   # platforms/<id>.yaml, kind: social
domain: agile-ai                    # domains/<id>.yaml
host: generic-chat                  # hosts/<id>.yaml; override per build with --host
identity_ref: identity.local.yaml   # your identity file (never committed)
```

## Sections, in the order to fill them

1. **`paths`**: where the pipeline, state files and run outputs live in your working
   folder.
2. **`pipeline`**: which steps each pipeline runs. Leave a step out and the orchestrator,
   inventory and checklist leave it out too. The build refuses a list where a step's
   required input has no producer.

   The steps you can drop are the tail (`03` through `08`, in any combination) and the
   archive scan (`01b`). Research, the spine and the edit step (`01`, `01c`, `02`) are the
   spine of the thing: the orchestrator assumes all three, and the handoff graph will refuse
   a list that omits one while keeping anything downstream.
3. **`features`**: optional machinery. Start with most of it off; turn things on as you need
   them. Each feature adds a state file (see `docs/07-state-files.md`).
4. **`article_types` and `modes`**: what you publish and how long. A type with `series_ref`
   uses the series from your identity file and the compound title format.
5. **`voice`**: your register, voice markers, the measured rules (paragraphs, antithesis,
   reader questions, banned formulas), opening rule, subheads, spelling locale and the
   word lists the audit uses.
6. **`content_bans`, `disclosure`, `gates`, `handoffs`**: what never ships, how AI use is
   disclosed, which gates halt, and what the archive scan requires from research.
7. **`budgets`**: how many searches and reads each step may spend.
8. **`rotation` and `pools`**: what varies from article to article, and the options for
   each axis. Any number of entries per pool.
9. **`cadence`, `publication_routing`, `cross_links`, `closing`**: when and where you
   publish, and how pieces link to each other and end.
10. **`titles`, `images`, `tags`, `distribution`, `audit`, `archive`, `discovery`,
    `metrics`**: per-step settings.
11. **`empirical`**: numbers from your own analytics. Each has a `status`; only `measured`
    values (with sample size, date and source file) are applied as evidence.

## Operator decision points

About thirty keys are choices the toolkit deliberately leaves to you. The schema marks them
`x-decision`; `docs/12-operator-decision-points.md` lists each with its choices, trade-off
and the example profile's value. The build fails if a decision that applies to your profile is
missing, so you cannot skip one by accident.

## Splitting a large profile

A profile can be split into fragments: put extra files in `profiles/<id>.d/*.yaml` and the
loader merges them into `profiles/<id>.yaml`. A key set to different values in two places
fails the build rather than silently winning.

## Check it

```
python build.py validate
python build.py --profile <id>
python build.py lint --profile <id>
```
