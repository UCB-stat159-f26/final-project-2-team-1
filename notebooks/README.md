# Notebook sequence

Implemented:

1. `01_data_audit.ipynb`: verify frozen data, screen coverage, reconcile events.
2. `02_geographic_panel.ipynb`: audit locations and build the shared monthly panels.

Planned: `03_descriptive_patterns.ipynb`, `04_between_within.ipynb`,
`05_sensitivity.ipynb`, `06_main_report.ipynb`, and `07_about.ipynb`.

Run `make all` from the repository root. Every implemented numbered notebook runs
in a new kernel using the active environment, in numeric order. Executed copies
are saved in ignored `build/executed/`; editable source notebooks are unchanged.
Interactive users should run notebook 01 before 02. Notebook 02 reads prepared
artifacts; no hidden variables are shared across notebooks. All computations use
imported package functions and frozen inputs. Later notebooks must retain the
numbered sequence and the main report should load saved results only.
