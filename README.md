# Traffic stops and collisions in Berkeley

**Authors:** Ted Dodampegamage, Suvan Kapoor, James Wang, and Yiwei Zhao

**Course:** UC Berkeley STAT 159

## Research question

Does the relationship between traffic stops and collisions differ when comparing
neighborhoods versus examining changes within the same neighborhood over time?

Areas with more recorded traffic stops may also have more collisions because of
differences in traffic volume, road networks, or activity. That comparison need
not describe what happens when stops change within the same area. This project
distinguishes between-area and within-area associations using Berkeley Police
Department records. It does not establish causal effects of enforcement.

## Data and study sample

The analysis uses frozen [BPD Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search)
Stop Data, Collision Data, and Calls for Service. The study period is January 2024
through December 2025. Fixed 2020 Census tracts serve as neighborhood proxies;
they are not named neighborhoods. Source definitions, retrieval dates, and hashes
are in [the source documentation](data/raw/README.md).

The prepared panel contains **34 tracts × 24 months = 816 rows**. It counts unique
vehicular stop events, collision layer records, and unique service-call incidents.
The geographic sample includes tracts with a majority of their area inside
Berkeley, clipped to the city boundary.

| Source | Prepared study events | Assigned to study tracts |
| --- | ---: | ---: |
| Vehicular stops | 5,998 | 5,965 |
| Collisions | 1,661 | 1,647 |
| Calls for Service | 120,428 | 98,253 |

These are counts of geographically matched recorded events. Source completeness
is unknown; passing the reporting screen supports an explicit snapshot-activity
assumption, not a claim that every event was recorded. Ambiguous block addresses
and missing locations are excluded. Call assignment rates range from 80.4% to
82.9% across study months, and missingness is not random. A second panel excludes
locations whose uncertainty reaches a tract boundary. The
[data contract](docs/data-contract.md) and [geographic method](docs/geographic-method.md)
explain eligibility, exclusions, and interpretation limits.

## Findings and status

Comparing tract averages gives a positive stop–collision association, while
monthly changes within the same tract show a much smaller association. The
joint model estimates **13.60 collisions per 100 stops between tracts** and
**−0.20 within tracts**, with a direct difference of **13.80** (95% tract-bootstrap
interval **9.37–20.04**). With total-call adjustment, the difference is **10.70**
(**0.77–20.59**). All slopes concern monthly recorded counts. The 100-stop scale
is a reporting convention; observed tract-month stops range from 0 to 66.

The within-slope interval spans negative and positive values, so the result is
not proof of no within-tract relationship. Quarterly aggregation, strict spatial
matching, and individual-tract omission preserve a positive between-minus-within
contrast, but the adjusted magnitude is sensitive to individual tracts. These
associations do not identify enforcement effects or collision risk without
traffic exposure. Total calls may overlap with police activity and collisions.

Data preparation and analysis notebooks 01–05 are complete. The main narrative
report, authentic author reflections, website, PDF, and Binder deployment remain
in development. [Analysis artifacts](docs/analysis-artifacts.md) lists the saved
figures, model tables, sample definitions, uncertainty, and interpretation limits.

## Installation

Prerequisites are Git, Make, and Conda (for example, Miniforge).

```sh
git clone https://github.com/UCB-stat159-f26/final-project-2-team-1.git
cd final-project-2-team-1
make env
conda activate berkeley-traffic
```

`make env` creates the environment from [environment.yml](environment.yml), or
updates it if it already exists, then installs the package in editable mode.
Set `CONDA=/absolute/path/to/conda` on Make commands if Conda is not on PATH.
Creation and updating were verified on macOS arm64 with Python 3.12.8 and
Miniforge Conda 26.9.4. Other platforms have not yet been verified.

## Reproduction and tests

Run from the repository root:

```sh
make check
make test
make data
make all
```

| Command | Behavior |
| --- | --- |
| `make check` | Check package import and Git whitespace |
| `make test` | Run data-preparation, model, bootstrap, sensitivity, and artifact-integrity tests |
| `make data` | Verify frozen inputs and rebuild event tables, location cache, audits, and both panels offline |
| `make all` | Execute every implemented numbered notebook in order, each in a fresh kernel |
| `make data-verify` | Verify all three raw snapshot checksums |
| `make references-verify` | Verify geographic snapshot and metadata checksums |
| `make data-refresh` | Explicitly replace BPD snapshots using the network |
| `make references-refresh` | Explicitly replace geographic references using the network |

Normal reproduction does not download new data. Refresh commands change analysis
inputs and require rebuilding and reviewing downstream audits. The data build
takes roughly a minute after installation on the verified machine. Analysis uses 2,000 whole-tract bootstrap replications per scenario
with seed 1592026; all five notebooks run through `make all`. Environment
installation depends on download speed.

Editable notebooks execute in this order:

1. [Data audit](notebooks/01_data_audit.ipynb).
2. [Geographic panel](notebooks/02_geographic_panel.ipynb).
3. [Descriptive patterns](notebooks/03_descriptive_patterns.ipynb).
4. [Between and within associations](notebooks/04_between_within.ipynb).
5. [Sensitivity analyses](notebooks/05_sensitivity.ipynb).

`make all` saves executed copies in `build/executed/`, leaving sources unchanged.
In JupyterLab, run these in order; each notebook uses saved inputs and works in
a fresh kernel. Notebook 05 loads the primary contrast table from notebook 04.
Later numbered report/About notebooks will be included automatically when added.

The modeling input is `data/processed/tract_month_panel.parquet`; a CSV companion
and `tract_month_panel_strict.parquet` are also provided. Reconciliation and
exclusion reports are in `outputs/audits/`. The data artifact manifest records
hashes
of frozen input manifests, implementation modules, and processed outputs.
`outputs/audits/analysis_manifest.json` also records exact analysis inputs,
software versions, seed, sample rules, code, notebooks, and result hashes.

If checksum verification fails, restore the committed input rather than silently
refreshing it. If notebook 02 is run before preparation, run `make data` or execute
notebook 01 first. Use the installed project environment to avoid missing imports.

## Repository structure

| Location | Purpose |
| --- | --- |
| `src/berkeley_traffic/` | Documented, reusable preparation, model, bootstrap, sensitivity, and execution functions |
| `notebooks/` | Data analysis notebooks; report and About notebooks will follow |
| `tests/` | Unit and integration tests |
| `data/raw/` | Frozen BPD source datasets and provenance |
| `data/reference/` | Frozen geographic references and metadata |
| `data/processed/` | Prepared events, cached matches, spatial tables, and monthly panels |
| `outputs/audits/` | Coverage, exclusions, geographic quality, and count reconciliation |
| `outputs/figures/`, `outputs/tables/` | Saved descriptive figures, model intervals, bootstrap draws, and sensitivity results |
| `docs/` | Data contracts, methods, and supporting project documentation |

Notebook checkpoints, environments, caches, and temporary builds are ignored.
Publication instructions and licenses for original code/content will be completed
with the final report; source-publisher attribution and available terms are
preserved in the raw/reference documentation.
