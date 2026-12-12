# Publication and verification record

Checks performed December 9–10, 2026.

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
tables scroll within their container at phone width.

## Published site and Binder

The team verified the [live site](https://ucb-stat159-f26.github.io/final-project-2-team-1/),
including all seven notebooks, the reproduction page, images, and navigation.
MathJax rendered all 19 equation nodes in the main report. Its final check
matched all 14 quoted estimates to the saved tables. The
[PDF](https://ucb-stat159-f26.github.io/final-project-2-team-1/notebooks/06_main_report.pdf)
loaded with the expected application/pdf content type.

On December 10, the BIDS Binder server launched commit `8839484` with
Python 3.12.8. All 73 tests passed and `make all PYTHON=python` executed
notebooks 01–07 in fresh kernels in 2 minutes 17 seconds. Processed data
matched the committed data. Model, bootstrap, and summary tables differed
by at most 4.7 × 10⁻¹³. Two figures differed only in rendered bytes.
