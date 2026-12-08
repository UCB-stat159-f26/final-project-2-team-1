# Analysis data contract

Primary input: `data/processed/tract_month_panel.parquet` (also available as CSV).
Strict geographic sensitivity: `data/processed/tract_month_panel_strict.parquet`.
Both contain 34 fixed 2020 tract proxies × 24 months (January 2024–December 2025):
816 unique, sorted tract-month rows. Never infer types from the CSV if Parquet is
available: tract IDs must retain their leading zeros.

| Column | Type | Meaning |
| --- | --- | --- |
| tract_id | string | 11-digit 2020 Census GEOID |
| month | string | YYYY-MM, inclusive study window |
| stop_count | nullable integer | Assigned unique vehicular stop events |
| collision_count | nullable integer | Assigned collision layer records |
| calls_total | nullable integer | Assigned unique service-call incidents |
| calls_public_noncollision | nullable integer | Unknown throughout; classification not independently verified |
| stop_coverage, collision_coverage, calls_coverage | boolean | Snapshot-activity assumption accepted because that source/month passes the explicit screen |
| primary_eligible | boolean | All three source-month flags pass |
| coverage_basis | string | Always snapshot_activity_assumption |

## Coverage assumption and interpretation

These data describe matched recorded events. Source reporting completeness is
unknown; it is not established by dates or volume. The preliminary screen checks
source span, at least 50% of median monthly volume, and no gap longer than seven
consecutive days without any records. It uses citywide raw records, not final
vehicular-stop or tract counts. All 72 source-months pass, so all 816 panel rows
are eligible **under this explicit assumption**. The model must not claim fully
observed enforcement, complete collisions, or complete service demand.

A zero is zero assigned records in a source-active month. It is not proof of no
unlocated or unreported events in that tract. A failed/missing source-month screen
produces null counts and false eligibility. Tests enforce that distinction.

## Geographic sample and selection

See `docs/geographic-method.md`. Inclusion uses tracts with at least 50% of area
inside Berkeley and clips to the city. The included tracts, geometry, and excluded
intersection slivers are frozen in the processed file and inclusion audit.

| Source | Prepared study events | Assigned to tracts | Monthly assignment range |
| --- | ---: | ---: | --- |
| Stops | 5,998 | 5,965 | 98.8–100.0% |
| Collisions | 1,661 | 1,647 | 96.8–100.0% |
| Calls | 120,428 | 98,253 | 80.4–82.9% |

Assignment loss is nonrandom. Ambiguous call blocks along tract borders are
excluded rather than arbitrarily allocated. Nominal point assignments with
uncertainty across a boundary remain in the primary panel and are removed from
the strict panel. Report both, and do not treat differences as only sampling noise.
Current city street references cannot verify historical address configuration.

Use total calls for the adjusted association and disclose that it includes police
activity and collision-related calls. Do not replace the unknown public/non-collision
column with zero or advertise it as an available classified measure.

## Reproduction and verification

The data build verifies source/reference hashes, prepares event tables, rebuilds
location matches, and aggregates both panels. `outputs/audits/panel_reconciliation.csv`
reconciles assigned events to panel totals by source/month and reports loss and
boundary ambiguity. `event_preparation.csv` partitions all raw records into retained
or excluded reasons. `geographic_assignment.csv` partitions prepared events by
assignment status and uncertainty. `location_cache.parquet` preserves successful
and unsuccessful unique matches; no network geocoder is required.

`data/processed/artifact_manifest.json` hashes inputs, processed Parquet/geometry
files, and Python implementation files. Refreshing sources or references requires
regenerating downstream artifacts and reviewing the audit; normal runs are offline.

James should filter primary_eligible consistently across compared models, verify
counts from the reconciliation file, and recompute between/within means on each
sensitivity sample. Do not silently combine new snapshots with this panel.
