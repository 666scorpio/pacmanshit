RUN = uv run --locked
CONFIG ?= config.test.json

.PHONY: install run debug clean lint lint-strict

install:
	uv sync --locked

run:
	$(RUN) python main.py $(CONFIG)

debug:
	$(RUN) python -m pdb main.py $(CONFIG)

clean:
	find . -path ./.venv -prune -o -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .mypy_cache

lint:
	$(RUN) flake8 . --extend-exclude=.venv
	$(RUN) mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
		--disallow-untyped-defs --check-untyped-defs

lint-strict:
	$(RUN) flake8 . --extend-exclude=.venv
	$(RUN) mypy . --strict

.PHONY: package
package:
	./package.sh
