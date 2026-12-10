# Publication and verification record

Date: December 9, 2026 (America/Los_Angeles). Phase: final report, About page,
website, PDF, Binder, and licensing (Yiwei Zhao). This record states what was
run, where, and what was observed. Items not observed are listed as unresolved.

## Starting state

`main` was at `cb69c47` (merge of PR #8), with no newer team commits, no open
pull requests, and no uncommitted work. Notebooks 01–05, the package, tests,
saved tables, figures, and manifests were complete. The methods and saved
outputs are documented in `docs/data-contract.md`, `docs/geographic-method.md`,
and `docs/analysis-artifacts.md`.

## Environment used

Linux x86-64 (cloud sandbox) with Python 3.12.3 in a virtual environment
holding exactly the packages and versions pinned in `environment.yml`
(pandas 2.2.3, numpy 2.1.3, geopandas 1.2.1, matplotlib 3.11.2, pyarrow 26.0.1,
nbclient 0.10.2, nbconvert 7.16.6), plus Quarto 1.7.32 and XeTeX (TeX Live
2023). Conda itself was not available on this machine, so `make env` was not
re-run here; the Conda path remains verified by Ted and Suvan on macOS arm64.
Make targets were run with `PYTHON=python` against the activated environment.

## Commands and results

| Command | Result |
| --- | --- |
| `python -m pytest` (before changes) | 54 passed |
| `make data-verify`, `make references-verify` | all source and reference checksums OK |
| `python -m berkeley_traffic.build notebooks` (01–05, before changes) | 5 notebooks executed in fresh kernels; see reproduction note below |
| `python -m pytest` (after changes) | 64 passed (54 original + 7 report + 3 publish tests) |
| `make all PYTHON=python` | notebooks 01–07 executed in order in fresh kernels |
| `make publication-check PYTHON=python` | check, test, all passed; no build outputs or checkpoints tracked |
| `make website PYTHON=python` | `_site/` rendered: index, notebooks 01–07, reproduce page, `notebooks/06_main_report.pdf` (13 pages); no Quarto errors or warnings |
| `make pdf PYTHON=python` | `build/06_main_report.pdf` rendered with XeTeX |
| `git diff --check` | clean |

### Reproduction of the completed analysis on Linux

Re-executing notebooks 01–05 reproduced every result table to floating-point
precision: the largest absolute difference across `model_results.csv`,
`sensitivity_results.csv`, `leave_one_tract_out_ranges.csv`, and
`tract_summary.csv` was 2.5 × 10⁻¹³, and the regenerated panels, event
tables, location cache, and tract geometry had identical contents
(`pandas.testing.assert_frame_equal`; Hausdorff distance 0 for every tract
polygon). The regenerated Parquet, GeoJSON, CSV, and PNG files were nonetheless
not byte-identical to the committed macOS-built files, so the two manifests
would record different hashes on this platform. The regenerated files were
discarded and the committed artifacts kept; no analysis result changed.
Earlier checks on macOS arm64 used Python 3.12.8 and Miniforge Conda 26.9.4.
Real environment creation and updating succeeded. After data preparation,
38 tests and notebooks 01–02 passed with an empty tracked-file diff. After
the analysis phase, 54 tests and notebooks 01–05 passed; analysis tables,
bootstrap draws and figures reproduced byte for byte. The primary bootstrap
took 3.55 seconds and the four sensitivity scenarios took 10.53 seconds.
These are historical verification results, not current test counts or runtime
guarantees.

James's follow-up work in PRs #15–#17 added sample, temporal-boundary and plot
tests, descriptive summaries, a between-tract regression figure, and complete
analysis-module provenance. With Python 3.12.8 and pinned PyPI packages,
73 tests and notebooks 01–07 passed. Processed data contents were unchanged;
model/bootstrap differences from Conda outputs were at most 1e-12, and
repeated runs in that environment were identical. The committed Conda outputs
were retained. These checks did not repeat Conda environment creation.

### Visual inspection of the rendered report

Full-page screenshots of `_site/notebooks/06_main_report.html` at 1280 px and
390 px widths, and rasterized pages of the PDF, were inspected. All four author
names appear in the HTML author block and on the PDF title page. The abstract,
numbered sections, cross-references, six figures with captions and alt text,
five loaded tables, and the final verification cell render in both formats. No
images were broken and the page did not overflow horizontally; wide result
tables scroll within their container at phone width. Equations render in the
PDF through LaTeX; in HTML they are rendered by MathJax, which the sandbox
could not load from its CDN, so HTML math rendering was verified only through
the generated markup and must be confirmed on the live site.

## What was added

- `src/berkeley_traffic/report.py` and `tests/test_report.py`: loading and
  formatting saved results, Markdown tables, and a drift check used by the
  report's last cell.
- `notebooks/06_main_report.ipynb`: the single editable narrative source.
- `notebooks/07_about.ipynb`: contributions from repository evidence;
  reflections not yet supplied are marked as awaiting member input.
- `_quarto.yml`, `index.qmd`, `reproduce.qmd`, `styles.css`: the website.
- `src/berkeley_traffic/publish.py`, `tests/test_publish.py`, Makefile targets
  `website`, `pdf`, `publication-check`: rendering from executed copies.
  Quarto writes execution results back into `.ipynb` sources, which is why
  rendering is staged from `build/executed/` rather than run in place.
- `.github/workflows/publish.yml`: GitHub Pages build and deployment.
- `postBuild`: Binder package installation.
- `LICENSE`: MIT for code, CC BY 4.0 for original content, data terms preserved.
- README and `docs/requirements-checklist.md` updates.

`src/berkeley_traffic/build.py` was left unchanged so that the committed data
and analysis manifests, which hash that file, remain valid. The analysis manifest now lists
`report.py` and `publish.py` following the provenance update in PR #17.

## Git workflow

Branches, in sequence: `publication/main-report` (report helpers, main
report, About; PR #9), `publication/site-and-pdf` (Quarto site, publish
module and Make targets, Pages workflow; PR #10),
`publication/binder-and-validation` (Binder, license, README, checklist,
this record; PR #11), and `publication/fix-about-history` (PR #12, below).
Each pull request was merged into `main` with a merge commit that preserves
the individual commits, following the repository's earlier pattern. Commits
are authored as Yiwei Zhao. The branches were pushed from the course
JupyterHub using the course's scoped GitHub credentials; no teammate review
of these pull requests occurred.

## Deployment and Binder (observed December 9, 2026)

- GitHub Pages: the repository's Pages source was changed from disabled to
  "GitHub Actions" (Settings > Pages). The first `Publish website` run
  (after PR #10) failed in `make website`: `actions/checkout` fetches one
  commit, so the About notebook's Git-history cell found no merged pull
  requests and raised on an empty table. PR #12 made that cell print a
  pointer to GitHub when fewer than two commits are available and set
  `fetch-depth: 0` in the workflow. The run for that merge (`3`) succeeded
  in 2 m 17 s with both `build` and `deploy` jobs green.
- Live site: <https://ucb-stat159-f26.github.io/final-project-2-team-1/>.
  The landing page, the main report, all five analysis notebooks, the About
  page, and the reproduction page load; navigation links resolve under the
  repository subpath; no image is broken. On the live main report all four
  author names appear, MathJax renders the 19 equation nodes, and the final
  cell reports that all 14 quoted estimates match the saved tables. The About
  page shows the merged pull request table (1–12) and the commit counts.
- Live PDF: <https://ucb-stat159-f26.github.io/final-project-2-team-1/notebooks/06_main_report.pdf>
  returns `application/pdf` (572 KB; 13 pages when rendered locally).
- Binder: the first attempt built the full image (environment, package
  install through `postBuild`, "berkeley_traffic installed for Binder") but
  mybinder.org dropped the build event stream ("Unhandled error watching for
  build events"), a service-side failure. The second launch of the badge URL
  (`HEAD`) pushed the image and started JupyterLab on
  `notebooks/06_main_report.ipynb` (BIDS federation member). Restart Kernel
  and Run All Cells executed every cell of the main report without error,
  ending with "All 14 quoted estimates and the quoted sample sizes match the
  saved tables." Notebooks 01–05 were not re-executed on Binder in this
  check.

## Binder execution of all notebooks (observed December 10, 2026)

- mybinder.org built the image for `main` at `8839484` (after PR #18), but
  the 2i2c federation member it routed to could not start a server ("Spawn
  failed: Cannot connect to host"), a service-side failure. The same commit
  was then built and launched on the BIDS member
  (`bids.mybinder.org/build/gh/UCB-stat159-f26/final-project-2-team-1/<sha>`).
- In a terminal of that Binder server (Python 3.12.8), `make test
  PYTHON=python` passed 73 tests and `make all PYTHON=python` executed
  notebooks 01–07 in fresh kernels in 2 m 17 s, exiting 0; the main report's
  final check therefore passed against the regenerated tables.
- Compared with the committed files, processed data had identical contents,
  model, bootstrap, and summary tables differed by at most 4.7e-13, and two
  figures differed only in rendered bytes. Nothing from the Binder session was
  committed.

## Unresolved requirements

- Personal reflections from Ted and Yiwei, in their own words.
- Team agreement on the contribution statements.
- Team confirmation of the licensing choice recorded in `LICENSE`.
- `ai-documentation.txt` (Suvan).
