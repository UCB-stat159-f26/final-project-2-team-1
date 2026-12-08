# Data layout

- `raw/`: three frozen BPD datasets, source manifest, hashes, and field dictionary.
- `reference/`: fixed Census2020 and frozen city geographic layers with provenance.
- `processed/`: event tables, location cache, spatial assignments, and primary/strict panels.

Run `make data` to rebuild offline; no manual download or geocoding is necessary.
Use `make data-refresh` or `make references-refresh` only for an explicit input
revision, then regenerate and review audits. The authoritative modeling input and
coverage assumptions are documented in `docs/data-contract.md`.
