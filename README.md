# Berkeley traffic stops and collisions

Does the relationship between traffic stops and collisions differ when comparing neighborhoods versus examining changes within the same neighborhood over time?

This final project will compare between-area and within-area associations using BPD stops, collisions, and calls for service. The planned study uses 2024–2025 monthly observations and fixed Census tracts as neighborhood proxies. It studies associations, not causal effects of enforcement.

**Authors:** Ted Dodampegamage, Suvan Kapoor, James Wang, and Yiwei Zhao.

## Current status

Subsection 1 establishes the project foundation. Data acquisition, analysis notebooks, findings, personal reflections, and publication are not complete. See the [implementation subsections](docs/implementation-plan.md), [research design](docs/research-design.md), and [requirements/feedback checklist](docs/requirements-checklist.md).

See [completed work and verification limits](docs/completed-work.md) for the exact starting state and merged commits.

## Sequential team handoff

**Suvan → Ted → James → Yiwei.** Copy the [master handoff prompt](docs/master-handoff-prompt.md) into your coding harness and set `ACTIVE_MEMBER` to your name. It defines each phase, interfaces, commits, checks, and the handoff gate. Read the [Suvan handoff](docs/handoffs/01-suvan.md) before beginning the data phase.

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

## Foundation setup and checks

Prerequisites: Git, Make, and Conda (for example, Miniforge). From the repository root:

```sh
git clone https://github.com/UCB-stat159-f26/final-project-2-team-1.git
cd final-project-2-team-1
git switch main
make env
make check
conda activate berkeley-traffic
jupyter lab
```

`make env` creates the named environment on the first run, updates it on later runs, and installs the local Python package in editable mode. Set `CONDA=/absolute/path/to/conda` when Conda is not on PATH. The foundation dependencies are pinned; geographic, statistical-modeling, Quarto, and PDF dependencies will be added and verified with their respective subsections.

`make help` lists the current commands. `make test` invokes pytest; with no analysis tests added yet, pytest reports no tests and exits unsuccessfully. `make all` deliberately exits with an explanatory error until the notebook workflow exists. Neither command currently certifies a completed analysis. Website, PDF, data-fetch, and Binder commands will arrive in later subsections.

Foundation verification on the development machine: package import, Python/TOML syntax, whitespace, ignore rules, and Makefile create/update/error control flow were checked. Conda is not installed on that machine, so real environment installation and dependency resolution remain unverified. Mock command checks do not substitute for those installation checks.

## Collaboration

Use focused branches and PRs. Commit a single coherent change with a descriptive message, check it, and push that increment before proceeding. Preserve meaningful commits during merges. Contributions and reflections must describe actual student work; obtain all members' agreement to contribution statements.

## Data and publication

Official sources come from the [BPD Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search). Frozen snapshots and data terms will be documented during ingestion. Website, PDF, Binder, and licensing are tracked deliverables; none is advertised as complete yet.

AI assistance is recorded in [ai-documentation.txt](ai-documentation.txt).
