# Data-preparation completion record

Date: December 8, 2026 (America/Los_Angeles).

## Completed scope

The assigned data-preparation scope is complete: frozen source/reference inputs,
event cleaning, geographic matching, primary and strict monthly panels, notebooks
01–02, data contracts, audits, and reproducible build commands. Ted supplied the
original snapshots and source checks in PR #4. Suvan requested completion of the
remaining work; those commits use Suvan's Git identity. Final contribution wording
and personal reflections still require the members' own input.

## Authoritative artifacts

- `data/processed/tract_month_panel.parquet`: 34 tracts × 24 months, 816 rows.
- `data/processed/tract_month_panel_strict.parquet`: same grid, excluding uncertain boundary locations.
- `data/processed/artifact_manifest.json`: input, code, and processed-output hashes.
- `docs/data-contract.md`: field definitions, eligibility, and limitations.
- `docs/geographic-method.md`: matching, tract selection, projection, and uncertainty.
- `outputs/audits/`: raw-row partitions, source screening, spatial exclusions, and monthly reconciliation.
- `notebooks/01_data_audit.ipynb` and `02_geographic_panel.ipynb`: executable data narratives.

Primary totals are 5,965 assigned vehicular stops, 1,647 collisions, and 98,253
calls. The data retain the January 2024–December 2025 study period. Public/non-collision
calls remain unknown; use total calls with overlap disclosed.

## Verification

Verified implementation commit: `d8fdc15` (subsequent completion documentation does
not change the implementation). Real Conda environment creation and updating
passed on macOS arm64, Conda 26.9.4, Python 3.12.8. The clean checkout passed:

```sh
make check
make test
make data
make all
make test
git diff --exit-code
```

The clean-checkout execution used the verified environment's Python through the
Makefile's PYTHON override after installing that checkout editable. All 38 tests
passed before and after reproduction. Both notebooks executed in fresh kernels,
and the final tracked-file diff was empty. Reference and source hashes passed.
No checkpoints, local environments, or executed build copies are tracked.

## Interpretation limits

Ready for the agreed recorded-event analysis: yes, under the explicit
snapshot-activity assumption. Reporting completeness remains unknown. Only
80.4–82.9% of prepared calls can be assigned in each month; exclusions are
nonrandom. The strict panel tests substantial location uncertainty and must be
reported alongside primary estimates. Counts describe matched records, not full
traffic exposure or all incidents. The collision-row unit is documented as an
assumption because a case identifier is not published.

Statistical models, the final report/site/PDF/Binder, contribution approval, and
member-supplied reflections are outside this completed data scope. Suvan will
supply AI documentation separately.
