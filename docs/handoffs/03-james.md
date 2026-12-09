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
