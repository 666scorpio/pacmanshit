PYTHON ?= python3
CONFIG ?= config.test.json

.PHONY: install run debug clean lint lint-strict

install:
	$(PYTHON) -m pip install -e ".[dev]"

run:
	$(PYTHON) pac-man.py $(CONFIG)

debug:
	$(PYTHON) -m pdb pac-man.py $(CONFIG)

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .mypy_cache

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
		--disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict

.PHONY: package
package:
	PYTHON="$(PYTHON)" ./package.sh
