# Analysis artifacts and interpretation

All paths below are relative to the repository root. Reproduce these artifacts
with `make all`, which executes notebooks 01–05 in order in fresh kernels.
Notebook sources remain editable and unchanged by execution; executed copies
are saved under ignored `build/executed/`. The report can load these artifacts
without fitting models or preparing data again.

## Sample and design

The primary sample is 34 fixed 2020 Census tract proxies × 24 calendar months
(January 2024–December 2025), totaling 816 rows. It includes 5,965 assigned
vehicular stops, 1,647 collision records, and 98,253 calls. Common-sample
selection requires eligible observed stops, collisions, and total calls, then
retains calendar periods represented in every input tract. Missing is never
zero. Both joint specifications use identical observations. Counts are not
traffic-adjusted risk; reporting completeness remains unknown.

Notebook 04 fits tract-mean OLS, tract/calendar-month fixed-effects OLS, and
joint mean/deviation models with and without mean/deviation total calls.
The joint models omit tract fixed effects because they absorb tract means.
Stop and call predictors are divided by 100. The scale is a reporting
convention: observed monthly stops range from 0 to 66, so a 100-stop change
would extrapolate beyond the monthly data. Coefficients divided by 100 express
the same fitted association per one event.

| `specification` | Outcome | Predictors | Fixed effects | Rows |
| --- | --- | --- | --- | --- |
| `between` | Tract mean of monthly collisions | Intercept; tract mean of monthly stops / 100 | None | 34 tract means |
| `within_fe` | Monthly collisions | Monthly stops / 100 | Tract and calendar year-month | 816 tract-months |
| `joint` | Monthly collisions | Intercept; tract mean stops / 100; monthly stops minus tract mean / 100 | Calendar year-month only | 816 tract-months |
| `joint_calls` | Monthly collisions | `joint` terms plus tract mean total calls / 100 and monthly calls minus tract mean / 100 | Calendar year-month only | 816 tract-months |

Sensitivity scenarios refit the same four specifications on their own samples:
quarterly sums with calendar year-quarter effects, the strict panel, and the
prior-month stop lag (or concurrent stops on the same lagged rows). Tract means
and deviations are recomputed on each sample.

Each scenario uses 2,000 whole-tract bootstrap draws, seed 1592026. Repeated
tracts are separate copies, implemented by equivalent multiplicity-weighted
OLS and tested against explicit resampling. Draws are paired across models;
the between-minus-within contrast is calculated within each draw. Intervals
are 2.5th/97.5th percentiles of successful fits. All 40,000 attempted fits
(5 scenarios × 4 specifications × 2,000 draws) succeeded in this run.
Dependence between neighboring tracts and geographic/reporting uncertainty
are not captured by this bootstrap.

## Figures

| Path under `outputs/figures/` | Caption and use | Interpretation limit |
| --- | --- | --- |
| `monthly_counts.png` | Monthly recorded stops, collisions, and calls across 34 tracts, Jan 2024–Dec 2025; separate count axes. | Citywide co-movement does not identify within-tract associations. |
| `count_distributions.png` | Distribution of each count over 816 tract-months. | Zeros indicate no assigned records under the coverage assumption. |
| `between_within_scatter.png` | Tract-average stop/collision counts beside deviations from tract means. | Within plot has not removed calendar-month effects. |
| `between_tract_fit.png` | Mean monthly collisions against mean monthly stops for 34 tracts, with the between-tract OLS line (13.60 per 100 stops) over the observed range. | Cross-sectional association of recorded counts; one high-stop tract sits far to the right, and the leave-one-tract-out results describe its influence. |
| `tract_activity_map.png` | Mean monthly recorded stops, collisions, and calls in clipped tract proxies; independent color scales. | Aggregate counts reflect activity and matching, not exposure-adjusted risk. |
| `calls_demand.png` | Mean monthly calls versus stops and collisions across 34 tracts. | Total calls include potentially overlapping police/collision activity. |
| `association_intervals.png` | Joint between, within, and direct-difference estimates with 95% tract-bootstrap intervals, with/without calls. | Conditional observational uncertainty, not causal effects. |
| `sensitivity_contrasts.png` | Direct contrasts under quarterly, strict-geographic, prior-month, and matched concurrent models. | Quarterly rows use quarterly count units; lagged results are exploratory. |
| `leave_one_tract_out.png` | Direct contrast after each tract omission; dashed line is the full-sample estimate. | Influence diagnostic, not confidence intervals; no tract is removed from the primary sample. |

## Tables

| Path under `outputs/tables/` | Contents | Interpretation limit |
| --- | --- | --- |
| `analysis_sample.csv` | Primary eligibility, exclusions, number of tracts/months, date window, and coverage assumption. | Eligibility rests on the snapshot-activity screen, not verified complete reporting. |
| `monthly_counts.csv` | Monthly sums for each of the three datasets. | Sums of geographically matched records; 17–20% of calls are unassigned in each month. |
| `tract_summary.csv` | Tract-level means, temporal standard deviations, minima/maxima, and zero shares. | Descriptive only; high-count tracts are retained. Read `tract_id` as a string to keep leading zeros. |
| `model_results.csv` | All primary slopes and direct contrasts, intervals, units, sample sizes, seed, attempted/successful/failed draws. `n_observations=34` for between-only OLS; its underlying `n_panel_observations=816`. | Associations in recorded counts; `period` in `units` is a calendar month. Not causal effects or exposure-adjusted risk. |
| `model_contrasts.csv` | Primary joint between-minus-within comparisons, with/without calls. | The direct answer to the research question; total calls overlap with stops and collisions, so the adjusted contrast is not a confounding correction. |
| `bootstrap_replicates.parquet` | Each primary replicate's coefficients and paired contrasts. | Spread reflects tract resampling only, not geographic matching, reporting, or spatial dependence. |
| `sensitivity_results.csv` | All sensitivity coefficients/intervals, with scenario, outcome and exposure periods. | Quarterly rows are in quarterly units; prior-month rows are exploratory. |
| `sensitivity_contrasts.csv` | Direct comparisons extracted from the sensitivity table. | Compare directions across scenarios; differences between scenario contrasts are not tested. |
| `sensitivity_samples.csv` | Scenario-specific periods, sample sizes, and current-period event totals. | In lag models the `stops` total describes current-period records, not lagged exposure. |
| `sensitivity_bootstrap_replicates.parquet` | All sensitivity replicate coefficients and direct contrasts. | Same limits as the primary replicates. |
| `leave_one_tract_out.csv` | Both joint-model coefficients and contrasts with each omitted GEOID identified. | Influence diagnostics, not uncertainty. Read `omitted_tract` as a string. |
| `leave_one_tract_out_ranges.csv` | Minimum and maximum omission estimates. | These ranges are not confidence intervals. |

Notebook 03 also displays, without saving separate files, the monthly
assignment-share range by source with a check that panel totals equal the
reconciliation audit, pooled tract-month distributions and zero shares, the
five tracts with the most events of each type, and correlations of total calls
with stops and collisions across tract means and within tracts.

`outputs/audits/bootstrap_diagnostics.csv` and
`outputs/audits/sensitivity_bootstrap_diagnostics.csv` record every attempted
fit with success and failure reason. `outputs/audits/analysis_manifest.json`
records input/artifact/code hashes, software versions, seed and sample rules.
The upstream `data/processed/artifact_manifest.json` records data preparation.
Neither manifest substitutes for reading the coverage and geographic audits.

## Findings available for the narrative report

The unadjusted between slope is 13.60 collisions per month per 100 stops
(95% interval 8.67–20.34), versus −0.20 within tracts (−2.63–2.20).
Their direct difference is 13.80 (9.37–20.04). With total-call adjustment,
the difference is 10.70 (0.77–20.59). The within interval includes both
positive and negative associations; it is not proof of no relationship.

The unadjusted quarterly contrast is 15.03 (7.34–22.62), in quarterly units.
The strict-geographic contrast is 16.27 (12.64–25.43), after retaining only
2,189 stops, 682 collisions and 31,197 calls. The exploratory prior-month
contrast is 15.43 (8.98–20.88); concurrent stops on the same 782 rows give
13.59 (9.14–19.58). We have not tested the difference between those two
contrasts. All unadjusted within-slope sensitivity intervals include zero.

Omission contrasts remain positive: 13.22–14.90 unadjusted, 4.08–13.55
calls-adjusted. Omitting tract 06001422902 gives the smallest adjusted
contrast, 4.08; this indicates sensitivity of the adjusted magnitude, not
a reason to delete that tract. These checks support a larger between-tract
association under the examined specifications, without identifying an
enforcement effect. Address exposure, reverse causation, source coverage,
spatial dependence, record-location errors, call overlap, and the short time
window in any final narrative.
