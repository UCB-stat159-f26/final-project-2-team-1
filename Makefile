.DEFAULT_GOAL := help
CONDA ?= conda
ENV_NAME := berkeley-traffic

.PHONY: help env check test data-verify data-refresh all

help:
	@echo "make env    Create or update the foundation Conda environment and install the package"
	@echo "make check  Check package import and Git whitespace in that environment"
	@echo "make test   Run the test suite"
	@echo "make data-verify   Check frozen source snapshots against their recorded checksums"
	@echo "make data-refresh  Download new source snapshots (changes analysis inputs; deliberate use only)"
	@echo "make all    Reserved for notebook execution; unavailable until notebooks are implemented"

env:
	@command -v "$(CONDA)" >/dev/null 2>&1 || { echo "Conda is required. Install Miniforge or set CONDA=/path/to/conda." >&2; exit 1; }
	@if "$(CONDA)" run -n "$(ENV_NAME)" python -c "pass" >/dev/null 2>&1; then \
		"$(CONDA)" env update -n "$(ENV_NAME)" -f environment.yml --prune; \
	else \
		"$(CONDA)" env create -n "$(ENV_NAME)" -f environment.yml; \
	fi
	"$(CONDA)" run --no-capture-output -n "$(ENV_NAME)" python -m pip install --no-deps --no-build-isolation -e .

check:
	"$(CONDA)" run --no-capture-output -n "$(ENV_NAME)" python -c "import berkeley_traffic; print('Package import passed')"
	git diff --check
	git diff --cached --check

test:
	"$(CONDA)" run --no-capture-output -n "$(ENV_NAME)" python -m pytest

data-verify:
	"$(CONDA)" run --no-capture-output -n "$(ENV_NAME)" python -m berkeley_traffic.sources

data-refresh:
	"$(CONDA)" run --no-capture-output -n "$(ENV_NAME)" python -m berkeley_traffic.sources --refresh

all:
	@echo "Analysis notebooks are not implemented yet. See docs/implementation-plan.md; this is not a completed analysis build." >&2
	@exit 1
