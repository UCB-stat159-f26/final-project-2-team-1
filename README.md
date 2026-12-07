# Traffic stops and collisions in Berkeley

**Authors:** Ted Dodampegamage, Suvan Kapoor, James Wang, and Yiwei Zhao

**Course:** UC Berkeley STAT 159

## Research question

Does the relationship between traffic stops and collisions differ when comparing neighborhoods versus examining changes within the same neighborhood over time?

Areas with more recorded traffic stops may also have more collisions because of differences in traffic volume, road networks, or activity. That comparison does not necessarily describe what happens when the number of stops changes within the same area. This project will distinguish these between-area and within-area associations using Berkeley Police Department records.

The planned analysis covers January 2024 through December 2025, subject to verification of reporting coverage. Fixed 2020 Census tracts will serve as neighborhood proxies. The analysis will describe associations rather than establish whether traffic stops cause or prevent collisions.

## Data and methods

The project will use three datasets from the [Berkeley Police Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search):

| Dataset | Intended use |
| --- | --- |
| Stop Data | Count recorded vehicular stop events by area and month |
| Collision Data | Count recorded collisions over the same areas and months |
| Calls for Service | Describe service demand and examine how adjustment for it changes the stop–collision association |

The analysis will compare area-level averages with changes within areas over time, accounting for shared calendar-month patterns. Data preparation will distinguish stop events from person-level records, document geographic exclusions, and preserve the distinction between missing reporting and zero recorded events. Source snapshots, data dictionaries, and provenance will accompany the analysis.

## Project status

The repository currently contains the project structure, Python package scaffold, environment specification, and initial build commands. Data preparation, analysis notebooks, statistical results, the report, and publication are still in development. No research findings are available yet.

## Installation

Install Git, Make, and Conda before running these commands:

```sh
git clone https://github.com/UCB-stat159-f26/final-project-2-team-1.git
cd final-project-2-team-1
make env
conda activate berkeley-traffic
```

`make env` creates the `berkeley-traffic` environment from [environment.yml](environment.yml), or updates it if it already exists, then installs the local Python package in editable mode. If Conda is not on your PATH, use `make env CONDA=/absolute/path/to/conda`.

Environment creation and in-place updating have been verified with Miniforge (conda 26.9.4) on macOS arm64. The environment includes the geospatial libraries (GeoPandas, Shapely, pyproj) and Parquet support used for data preparation. Additional analysis and publishing dependencies will be documented as they are introduced.

## Execution and testing

Run commands from the repository root:

| Command | Purpose and current availability |
| --- | --- |
| `make help` | List available commands |
| `make env` | Create or update the environment and install the package |
| `make check` | Check package import and Git whitespace; requires the environment |
| `make test` | Run pytest; no analysis tests have been added yet, so it currently exits with no tests collected |
| `make all` | Intended entry point for full reproduction; currently exits with an explanatory error because the notebooks are not yet implemented |
| `jupyter lab` | Open JupyterLab after activating the environment |

Full analysis execution, website/PDF generation, and Binder instructions will be added when those workflows are implemented and verified.

## Repository structure

| Location | Purpose |
| --- | --- |
| `src/berkeley_traffic/` | Reusable Python analysis functions; currently a package scaffold |
| `notebooks/` | Analysis notebooks, the main report, and author contributions/reflections |
| `tests/` | Unit and integration tests |
| `data/raw/` | Frozen source datasets |
| `data/reference/` | Geographic boundaries and reference inputs |
| `data/processed/` | Cleaned data and the monthly analysis panel |
| `outputs/audits/` | Data-quality and exclusion summaries |
| `outputs/figures/` | Figures used in the analysis and report |
| `outputs/tables/` | Summary statistics and model results |
| `docs/` | Supporting project documentation |

The data, test, notebook, and analysis-output directories are reserved for work still in development. Notebook checkpoints, local environments, caches, and temporary builds are excluded from version control.
