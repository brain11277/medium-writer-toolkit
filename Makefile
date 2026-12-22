# Prefer a local virtualenv when there is one, so `make test` works straight after
# `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`.
PY ?= $(shell [ -x .venv/bin/python ] && echo .venv/bin/python || echo python3)
PROFILE ?= example-medium

.PHONY: build all validate lint test golden rendered skill clean list release-check

build:
	$(PY) build.py build --profile $(PROFILE)

all:
	$(PY) build.py build --all

validate:
	$(PY) build.py validate

lint:
	$(PY) build.py lint

list:
	$(PY) build.py list

test:
	$(PY) -m unittest discover -s tests -v

golden:
	$(PY) build.py build --all --update-golden

# The committed renders under rendered/: rebuild on a version bump, not every commit.
rendered:
	$(PY) build.py rendered

# The agent-skill package: dist/skill/medium-writer-toolkit.zip, one folder, SKILL.md at its root.
skill:
	$(PY) build.py skill

# Everything that must pass before publishing or tagging a release.
release-check:
	$(PY) build.py validate
	$(PY) build.py docs --check
	$(PY) build.py lint
	$(PY) build.py rendered --check
	$(PY) -m unittest discover -s tests

clean:
	find dist -mindepth 1 ! -name .gitkeep -exec rm -rf {} +
