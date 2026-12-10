# Publication and verification record

Date: December 9, 2026 (America/Los_Angeles). Phase: final report, About page,
website, PDF, Binder, and licensing (Yiwei Zhao). This record states what was
run, where, and what was observed. Items not observed are listed as unresolved.

## Starting state

`main` was at `cb69c47` (merge of PR #8), with no newer team commits, no open
pull requests, and no uncommitted work. Notebooks 01–05, the package, tests,
saved tables, figures, and manifests were as described in
`docs/handoffs/03-james.md`.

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
Reproduction on macOS arm64 was byte-identical per `docs/handoffs/03-james.md`.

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
- `notebooks/07_about.ipynb`: contributions from repository evidence; all
  reflections and James's statement marked as awaiting member input.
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
and analysis manifests, which hash that file, remain valid. The manifests do
not yet list `report.py` or `publish.py`; the next `make all` on the team's
macOS environment will add them, as happened for earlier modules.

## Git workflow

Branches, in sequence, each with pushes between increments once credentials
were available: `publication/main-report` (report helpers, main report, About),
`publication/site-and-pdf` (Quarto site, publish module and Make targets,
Pages workflow), and `publication/binder-and-validation` (Binder, license,
README, checklist, this record). Commits are authored as Yiwei Zhao.

## Unresolved requirements

- Personal reflections from Ted, Suvan, James, and Yiwei, in their own words.
- Team agreement on the contribution statements, and James's own account.
- Team confirmation of the licensing choice recorded in `LICENSE`.
- `ai-documentation.txt` (Suvan).
- Live GitHub Pages deployment: requires the repository's Pages source to be
  set to GitHub Actions and a push to `main`; the workflow run and the live
  URL have not yet been observed.
- Binder: an actual build and launch have not yet been observed; the badge
  points at `HEAD` of the default branch.
- HTML math rendering on the live site (MathJax from CDN).
