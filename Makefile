.DEFAULT_GOAL := help
CONDA ?= conda
ENV_NAME := berkeley-traffic

.PHONY: help env check test all

help:
	@echo "make env    Create or update the foundation Conda environment and install the package"
	@echo "make check  Check package import and Git whitespace in that environment"
	@echo "make test   Run analysis tests (added with analysis functions in later subsections)"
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

all:
	@echo "Analysis notebooks are not implemented yet. See docs/implementation-plan.md; this is not a completed analysis build." >&2
	@exit 1
