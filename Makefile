PY ?= python3
PROFILE ?= example-medium

.PHONY: build all validate lint test golden clean list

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

clean:
	find dist -mindepth 1 ! -name .gitkeep -exec rm -rf {} +
