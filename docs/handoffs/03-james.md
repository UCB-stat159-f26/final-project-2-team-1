# Statistical analysis completion record

Suvan Kapoor completed the statistical-analysis scope assigned to James Wang,
using Suvan's existing Git identity. This is a technical completion record,
not a member reflection or an agreed author-contribution statement. Those
statements still require authentic member input and team agreement.

## Implemented work

Notebook 03 describes the common sample, all three datasets, geographic
exclusions, sparse counts, temporal variation, tract means and aggregate maps.
Notebook 04 fits between, within tract/calendar-month fixed-effects, joint,
and calls-adjusted joint associations. Notebook 05 checks quarterly counts,
strict spatial assignment, every tract omission, and exploratory prior-month
stops with a concurrent comparator on the same sample.

Reusable functions live in `src/berkeley_traffic/analysis_data.py`, `models.py`,
`bootstrap.py`, `sensitivity.py`, `plotting.py`, and `analysis_provenance.py`; scientific
functions have input/output docstrings and targeted tests. Tests cover known
opposite slopes, scaling, explicit fixed-effect equivalence, copied bootstrap
IDs, paired contrasts, seed reproducibility, rank failures, complete quarters,
calendar-aware lags, missing counts, sample alignment and saved-result integrity.

The detailed artifact index, captions and scientific limitations are in
[analysis-artifacts.md](../analysis-artifacts.md). The analysis manifest records
exact input, code, notebook and output hashes. No raw or reference snapshot was
refreshed. Total calls are used because public-initiated non-collision calls
remain unverified; that unknown subset has not been filled with zeros.

## Results

The primary unadjusted direct contrast is 13.80 collisions per month per 100
stops (95% interval 9.37–20.04); after total-call adjustment it is 10.70
(0.77–20.59). The between association is larger under all examined
specifications. The within association is imprecise, and adjusted magnitudes
are sensitive to individual tracts. These are observational count associations,
not identified enforcement effects or exposure-adjusted collision risks.

## Integration boundary

The next narrative work can read committed tables and figures without
substantive recomputation. Notebook 04 provides primary interpretation;
notebook 05 describes sensitivity-specific units and limitations. Preserve
those distinctions in the main report and website, and include all four
authors. Do not write personal reflections for other members or claim their
agreement. The report/About notebooks, website/PDF, Binder and final licensing
remain separate unfinished deliverables. Suvan is handling AI documentation;
this phase did not create or modify that file.

## Git history

The descriptive work is in PR #6 (`analysis/descriptive-patterns`); primary
models are in PR #7 (`analysis/between-within`). The robustness branch
`analysis/robustness` contains the temporal transformations, sensitivity models,
results, provenance and completion documentation in separate tested commits.
These are actual sequential increments, with pushes between them. Merge commits
preserve the implementation history; no teammate review is implied.

## Verification

`make all` executed notebooks 01–05 in separate fresh kernels successfully.
The rebuilt analysis tables, bootstrap draws, figures and analysis manifest
matched the previously saved artifacts byte for byte; the upstream manifest
only gained hashes for the newly added modules. The frozen panels and their
counts were unchanged. `make test check` passed 54 tests, package import, and
Git whitespace checks. All 40,000 attempted bootstrap model fits succeeded.
Primary bootstrap runtime was 3.55 seconds and the four sensitivity scenarios
took 10.53 seconds on the verified macOS arm64 environment; these are observed
runtimes, not promises for other machines. Plot labels were subsequently
clarified and notebooks 04–05 re-executed without changing numerical results.

The final shared plotting helper was verified by another complete `make all`;
all numerical tables and bootstrap diagnostics remained unchanged. A real
`make env` update with the pinned Matplotlib dependency succeeded, followed
by `make test check` through the Conda command path (54 passed). A tracked-file
audit found no notebook checkpoints, environments, caches, or build outputs.

## Follow-up review by James Wang

James Wang checked the merged analysis against the assigned scope after the
publication work and added follow-up commits with his own Git identity on
`analysis/descriptive-patterns`, `analysis/between-within`, and
`analysis/robustness`, merged through pull requests #15, #16, and #17
without teammate review.

The analysis manifest had been written before `report.py` and `publish.py`
existed, so executing notebook 05 from a clean `main` changed a tracked file.
A test now requires the manifest to list every current module, analysis
notebook, figure, and table, and the manifest was rewritten.

Notebook 03 now asserts that panel totals equal the assigned counts in
`outputs/audits/panel_reconciliation.csv` and shows monthly assignment shares
by source (calls 80.4–82.9%). It reports pooled tract-month distributions and
the five tracts with the most events of each type, which hold 42% of stops,
33% of collisions, and 41% of calls; these tracts are retained. The
within-tract scatter is labelled by its 816 tract-months. Calls for service
have their own section: total calls correlate with stops (0.76) and collisions
(0.70) across tract means, but only weakly within tracts (0.16 and 0.13).
Notebook 04 saves `between_tract_fit.png`, the between-tract OLS line over the
observed tract means, and states the within-tract estimand in plain terms.
New tests cover sample guards, stops without between or within variation,
lags and quarters across a year boundary, and the interval plotting helper.
The artifact index lists the exact specifications and an interpretation limit
for every saved table. No estimate, interval, sample, or frozen input changed.

Conda was not installed on the machine used for this follow-up, so checks
used Python 3.12.8 with the pinned package versions from PyPI wheels. In that
environment `make check test all` passed 73 tests and executed notebooks
01–07 in fresh kernels. Processed data had identical contents and all figures
and descriptive tables were byte-identical. Model and bootstrap tables
differed from the committed Conda outputs only by floating-point noise (at
most 1e-12), consistent with a different BLAS library; repeated runs in that
environment were identical. The committed Conda tables were therefore kept.
Real `make env` creation and byte-identical reproduction were not repeated
for this follow-up.
