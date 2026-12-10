.DEFAULT_GOAL := help
CONDA ?= conda
ENV_NAME := berkeley-traffic
PYTHON ?= "$(CONDA)" run --no-capture-output -n "$(ENV_NAME)" python

.PHONY: help env check test data data-verify data-refresh references-verify references-refresh notebooks all website pdf publication-check

help:
	@echo "make data   Rebuild audited events, geographic assignments, and panels offline"
	@echo "make notebooks   Execute numbered notebooks into build/executed"
	@echo "make env    Create or update the Conda environment and install the package"
	@echo "make check  Check package import and Git whitespace in that environment"
	@echo "make test   Run the test suite"
	@echo "make data-verify   Check frozen source snapshots against their recorded checksums"
	@echo "make data-refresh  Download new source snapshots (changes analysis inputs; deliberate use only)"
	@echo "make all    Execute all implemented numbered notebooks in dependency order"
	@echo "make website   Execute the notebooks and render the Quarto website and report PDF into _site/"
	@echo "make pdf    Execute the notebooks and render only the main report to build/06_main_report.pdf"
	@echo "make publication-check   Run tests, execute all notebooks, and check that no build output is tracked"

env:
	@command -v "$(CONDA)" >/dev/null 2>&1 || { echo "Conda is required. Install Miniforge or set CONDA=/path/to/conda." >&2; exit 1; }
	@if "$(CONDA)" run -n "$(ENV_NAME)" python -c "pass" >/dev/null 2>&1; then \
		"$(CONDA)" env update -n "$(ENV_NAME)" -f environment.yml --prune; \
	else \
		"$(CONDA)" env create -n "$(ENV_NAME)" -f environment.yml; \
	fi
	"$(CONDA)" run --no-capture-output -n "$(ENV_NAME)" python -m pip install --no-deps --no-build-isolation -e .

check:
	$(PYTHON) -c "import berkeley_traffic; print('Package import passed')"
	git diff --check
	git diff --cached --check

test:
	$(PYTHON) -m pytest

data-verify:
	$(PYTHON) -m berkeley_traffic.sources

data-refresh:
	$(PYTHON) -m berkeley_traffic.sources --refresh

references-verify:
	$(PYTHON) -m berkeley_traffic.references

references-refresh:
	$(PYTHON) -m berkeley_traffic.references --refresh

data: data-verify references-verify
	$(PYTHON) -m berkeley_traffic.build data

notebooks: data-verify references-verify
	$(PYTHON) -m berkeley_traffic.build notebooks

all: notebooks

# Publication. Both targets execute the notebooks through the same runner as
# `make all`, stage the executed copies under build/site, and render with
# Quarto (1.7 or later on PATH). The PDF needs a LaTeX engine; `quarto install
# tinytex` provides one. Sources are never modified by rendering.
website: data-verify references-verify
	@command -v quarto >/dev/null 2>&1 || { echo "Quarto is required: https://quarto.org/docs/get-started/" >&2; exit 1; }
	$(PYTHON) -m berkeley_traffic.publish site

pdf: data-verify references-verify
	@command -v quarto >/dev/null 2>&1 || { echo "Quarto is required: https://quarto.org/docs/get-started/" >&2; exit 1; }
	$(PYTHON) -m berkeley_traffic.publish pdf

publication-check: check test all
	@if git ls-files --error-unmatch _site _freeze build 2>/dev/null | grep -q .; then \
		echo "Build outputs are tracked by Git" >&2; exit 1; fi
	@if git ls-files | grep -q '\.ipynb_checkpoints'; then \
		echo "Notebook checkpoints are tracked by Git" >&2; exit 1; fi
	@echo "Publication check passed: tests, all notebooks, and no tracked build outputs"
