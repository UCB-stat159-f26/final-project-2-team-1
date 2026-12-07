# Berkeley traffic stops and collisions

Does the relationship between traffic stops and collisions differ when comparing neighborhoods versus examining changes within the same neighborhood over time?

This final project will compare between-area and within-area associations using BPD stops, collisions, and calls for service. The planned study uses 2024–2025 monthly observations and fixed Census tracts as neighborhood proxies. It studies associations, not causal effects of enforcement.

**Authors:** Ted Dodampegamage, Suvan Kapoor, James Wang, and Yiwei Zhao.

## Current status

Subsection 1 establishes the project foundation. Data acquisition, analysis notebooks, findings, personal reflections, and publication are not complete. See the [implementation subsections](docs/implementation-plan.md), [research design](docs/research-design.md), and [requirements/feedback checklist](docs/requirements-checklist.md).

## Repository layout

| Location | Purpose |
| --- | --- |
| `src/berkeley_traffic/` | One importable Python package for reusable functions |
| `notebooks/` | Analysis, main report, and About notebooks |
| `tests/` | Tests added alongside analysis functions |
| `data/raw/` | Frozen source snapshots |
| `data/reference/` | Geographic reference inputs |
| `data/processed/` | Reproducible intermediate data |
| `outputs/` | Saved figures, tables, and audit artifacts |
| `docs/` | Design, implementation sequence, and deliverable checklist |

Keep notebook checkpoints and transient build files out of version control. Do not add a second general-purpose scripts directory.

## Collaboration

Use focused branches and PRs. Commit a single coherent change with a descriptive message, check it, and push that increment before proceeding. Preserve meaningful commits during merges. Contributions and reflections must describe actual student work; obtain all members' agreement to contribution statements.

## Data and publication

Official sources come from the [BPD Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search). Frozen snapshots and data terms will be documented during ingestion. Website, PDF, Binder, and licensing are tracked deliverables; none is advertised as complete yet.

AI assistance is recorded in [ai-documentation.txt](ai-documentation.txt).
