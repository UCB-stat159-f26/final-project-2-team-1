# Notebook sequence

Implemented:

1. `01_data_audit.ipynb`: verify frozen data, screen coverage, reconcile events.
2. `02_geographic_panel.ipynb`: audit locations and build the shared monthly panels.
3. `03_descriptive_patterns.ipynb`: describe counts, temporal/tract variation, calls and aggregate maps.
4. `04_between_within.ipynb`: fit primary count associations and paired tract-bootstrap intervals.
5. `05_sensitivity.ipynb`: check time aggregation, strict geography, tract influence and lagged stops.
6. `06_main_report.ipynb`: the narrative report; loads saved tables and figures only and verifies every quoted value.
7. `07_about.ipynb`: author contributions and reflections.

Run `make all` from the repository root. Every implemented numbered notebook runs
in a new kernel using the active environment, in numeric order. Executed copies
are saved in ignored `build/executed/`; editable source notebooks are unchanged.
Interactive users should run notebooks in the same order. Notebook 02 reads
prepared events, 03–05 read prepared panels, and 05 reads primary contrasts
saved by 04. No hidden variables are shared across notebooks. Scientific
transformations and models use imported package functions and frozen inputs.
The numbered sequence must stay consecutive; the main report loads saved results
only, and the website is rendered from executed copies (`make website`). See `docs/analysis-artifacts.md` for figure/table captions,
units, samples and interpretation limits.
