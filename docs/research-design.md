# Research design

## Agreed question

Does the relationship between traffic stops and collisions differ when comparing neighborhoods versus examining changes within the same neighborhood over time?

The team has completed its proposal and agreed on this question. This project develops an original analysis, not a replication of the 2024 BPD Annual Report. The proposal is not being reopened.

## Team

| Member | Email |
| --- | --- |
| Ted Dodampegamage | thevindu@berkeley.edu |
| Suvan Kapoor | kapoor_suvan@berkeley.edu |
| James Wang | yaoww@berkeley.edu |
| Yiwei Zhao | yiweizhao01@berkeley.edu |

Names belong on the final report, PDF, website, and About notebook. Work ownership and contribution statements must reflect actual work. Each member supplies their own reflection; all members agree to the contribution descriptions.

## Data and observation unit

Use BPD Stop Data, Collision Data, and Calls for Service. The primary period is January 2024 through December 2025, conditional on a coverage audit. Use fixed 2020 Census tracts as explicitly labeled neighborhood proxies; retain only events within the city boundary. The implemented geographic rule includes tracts with at least 50% of their area inside Berkeley, clips them to the city, and audits excluded adjacent-city fragments (see geographic-method.md). A panel row represents one tract in one calendar month.

Count vehicular stop events, not people: reconcile person records using the agency stop identifier and audit disagreements. Establish collision row semantics before counting. Count calls by incident identifier. Missing reporting must remain missing rather than becoming zero.

Planning inspection identified these official ArcGIS items; implementation must verify and freeze their contents:

| Source | ArcGIS item ID | Role |
| --- | --- | --- |
| Stops, 2024–current CSV | 078f7d987228453ca30cf7a99311d8de | Vehicular stop events |
| Collisions, 2011–current service | fcb1720b81844fed9d2212ffe2f35c74 | Recorded collision events |
| Calls, 2019–current CSV | 272dfb0d5c5144679368fb2f97422a35 | Recorded service demand |

Source portal: https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search

The calls CSV inspected during planning covered 2024–2025; its similarly named service table ended in 2023. Use the CSV and validate its dates rather than relying on the title. These observations are planning notes, not a completed data audit. The raw snapshots are now committed with checksums in data/raw/manifest.json.

## Geographic preparation

Use valid published coordinates or collision geometry first. Match remaining published addresses and intersections through a documented geocoding process with cached responses, match-quality indicators, and version information. Reject ambiguous matches. Record missing, invalid, out-of-city, and boundary-ambiguous locations and report their frequency by source and year. Use fixed tract boundaries and consistent coordinate reference systems.

Assess whether exclusions undermine the comparison before modeling. Do not infer full coverage from the earliest and latest event dates. Publish aggregate maps rather than individual event locations.

## Primary comparisons

1. Between tracts: relate average monthly collision counts to average monthly vehicular-stop counts across tracts over a common eligible period.
2. Within tracts: fit a linear model of monthly collisions on monthly stops with tract and calendar-month fixed effects.
3. Direct comparison: fit a joint model containing tract-average stops, deviations from those averages, and calendar-month effects. Report both slopes and their difference, not a comparison of separate significance labels.

Scale stop predictors in units of 100 events. Report counts, sample sizes, uncertainty, and the eligible observations. Use the same observations for directly compared specifications. Bootstrap whole tracts with their time series, 2,000 replications, seed 1592026. Duplicate sampled tracts must receive distinct bootstrap identifiers. Explain that tract resampling does not eliminate dependence between neighboring tracts.

## Third dataset and sensitivity analyses

Describe service-demand patterns, then add tract-average and within-tract calls measures to the joint model. Prefer documented public-initiated, non-collision calls when classification is supported. Also report total-call sensitivity, disclosing overlap with traffic stops and collisions. If a clean subset cannot be defined, use total calls with that limitation explicitly stated; never invent category meanings.

Prespecified checks: quarterly aggregation, exclusion of ambiguous geographic matches, leave-one-tract-out estimates, prior-month stop associations, and models with and without calls adjustment. Keep exploratory findings labeled.

## Interpretation and artifacts

The estimates describe associations, not effects of enforcement. Discuss reverse causation, traffic exposure, reporting and location errors, seasonality, spatial dependence, and the two-year window. Counts are not collision risk without an exposure denominator.

Save the audit, cleaned event summaries, tract-month panel, figures, model tables, and sensitivity results. The editable main report notebook loads these artifacts without substantive recomputation. Write the report in connected prose and derive the PDF and website from that same narrative source.
