# Quickstart

Five minutes from clone to a pipeline you can run.

## 1. Install

Python 3.10 or later, and two packages:

```
pip install -r requirements.txt
```

## 2. Build an example

```
python build.py --profile example-medium
```

This renders `dist/example-medium/<host>/` for the profile's default host. To render
for a different AI tool, name its host:

```
python build.py --profile example-medium --host generic-chat
```

`python build.py list` shows every profile, platform, domain and host. `python build.py build
--all` renders every profile for every host.

## 3. Run it

Open the rendered folder and read `RUNBOOK.md`: it says what to copy into your working
folder, what your assistant does on that host, and which settings to check before your first
article. `INVOCATION.md` has every phrase to paste.

Using a chat assistant with no tools at all? Build for `generic-chat`. Every step still runs;
wherever a tool would be used, the step tells you exactly what to paste in or save out.

## 4. Make it yours

1. Copy `identity.example.yaml` to `identity.local.yaml` and fill in your name,
   publications, series and account IDs. It is gitignored and never committed.
2. Build any example and paste its `SETUP-PROMPT.md` into your assistant. It interviews you
   through every option (`docs/12-operator-decision-points.md`) and writes a profile.
3. Save it as `profiles/<your-id>.yaml`, then:

```
python build.py validate
python build.py --profile <your-id>
python build.py lint --profile <your-id>
```

If your platform or subject area has no file yet, see `docs/04-authoring-a-platform.md` and
`docs/05-authoring-a-domain.md`.
