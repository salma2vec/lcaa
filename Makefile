PYTHON := .venv/bin/python
PIP := $(PYTHON) -m pip
PYTEST := $(PYTHON) -m pytest

.PHONY: install test test-contracts test-environments test-evaluation smoke

install:
	$(PIP) install -e .[dev]

test:
	$(PYTEST) -q

test-contracts:
	$(PYTEST) -q tests/contracts

test-environments:
	$(PYTEST) -q tests/environments

test-evaluation:
	$(PYTEST) -q tests/evaluation tests/examples

smoke:
	$(PYTEST) -q tests/examples
