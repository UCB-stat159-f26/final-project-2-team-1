# Deliverable and feedback checklist

Source: [course instructions](../instructions.md). This checklist tracks evidence, not promises. Unchecked items are unfinished.

## Assignment deliverables

- [x] Record the team's agreed question and completed proposal status.
- [x] Record all four authors and contact information.
- [x] Use at least three BPD datasets in substantive analysis. Evidence: notebook 03 service-demand patterns; notebook 04 total-call adjusted stop/collision models; notebook 05 sensitivity checks.
- [x] Freeze data or reproducible subsets with provenance and checksums. Evidence: `data/raw/manifest.json`, `data/raw/README.md`, `make data-verify`.
- [x] Import separately defined, documented, tested Python functions. Evidence: source/coverage/event/geography/panel modules, unit tests, and executed notebooks 01–02.
- [x] Complete analysis notebooks 01–05 and saved figures/tables. Evidence: successful five-notebook fresh-kernel `make all`; `docs/analysis-artifacts.md`.
- [x] Provide one main report notebook with no significant computation. Evidence: `notebooks/06_main_report.ipynb` loads saved tables and figures through `berkeley_traffic.report`; its last cell verifies every quoted value; rendered to HTML and PDF from the same source (`docs/publication-record.md`).
- [x] Explain data assumptions, statistical justification, and limitations in notebooks 03–05 and `docs/analysis-artifacts.md`, carried into the main report's data, model, and limitations sections.
- [ ] Include actual contributions agreed upon by all members in an About notebook. Status: `notebooks/07_about.ipynb` states each member's contributions from repository evidence, including James's follow-up pull requests #15–#17; all-member agreement is pending.
- [x] Include a personal reflection from every member in that notebook. Evidence: Ted (#22), Suvan (#20), James (#18), and Yiwei each added their own reflection to `notebooks/07_about.ipynb`.
- [x] Verify environment creation and updating from environment.yml. Evidence: real `make env` create and update runs with Miniforge conda 26.9.4 on macOS arm64 (Ted, `feat/data-snapshots`); updated analysis environment verified with pinned Matplotlib by Suvan.
- [x] Make all executes every implemented numbered notebook in dependency order with fresh kernels. Evidence: notebooks 01–07 executed by `make all` on Linux x86-64 (`docs/publication-record.md`).
- [x] Set seeds for stochastic work. Evidence: seed 1592026, 2,000 tract-bootstrap replications per scenario, saved diagnostics and analysis manifest.
- [ ] Demonstrate meaningful commits, branches, and actual team collaboration. Status: merged PRs contain commits by Suvan (#1–#3, #5–#8), Ted (#4), Yiwei (#9–#14), and James (#15–#17). No PR has been reviewed by a teammate.
- [x] Complete README setup, testing, execution, automation, website, PDF, and Binder instructions.
- [ ] State code/content licenses and preserve third-party data terms. Status: `LICENSE` states MIT for code, CC BY 4.0 for original content, and the publishers' terms for data; team confirmation of this choice is pending.
- [x] Exclude checkpoints, caches, environments, and accidental files from Git. Verified tracked-file audit.
- [x] Verify Binder execution and display its badge in README and website. Evidence: badge in README and on the site; the badge URL built and launched JupyterLab on mybinder.org, the main report ran end to end there, and `make all` later executed notebooks 01–07 on a Binder server (`docs/publication-record.md`).
- [ ] ai-documentation.txt will be supplied by Suvan; no file was added during data-preparation completion.
- [x] Publish a Quarto-generated website on GitHub Pages. Evidence: <https://ucb-stat159-f26.github.io/final-project-2-team-1/> deployed by `.github/workflows/publish.yml` (run 3 succeeded); live pages and PDF checked (`docs/publication-record.md`).

## Project 2 feedback carried forward

- [x] Missing reflection: all four members supplied their own reflections in their own pull requests.
- [x] Inconsistent comments: documented analysis functions with consistent sample/scaling assumptions, supported by tests.
- [x] Large code blocks: notebooks 03–05 use sectioned narrative and short analysis cells with imported model/bootstrap/sensitivity helpers.
- [x] Code/scripts confusion: one reusable package, separate analysis notebooks.
- [x] No editable report: `notebooks/06_main_report.ipynb` is the single editable source of the HTML and PDF.
- [x] Fragmented subreports: the main report is one connected narrative that links to the supporting notebooks.
- [x] Missing names: all four authors appear in the rendered HTML and on the PDF title page (verified visually, `docs/publication-record.md`).
- [x] Bullet-heavy report: the main report's interpretation is written in paragraphs; lists are limited to the dataset descriptions and the notebook index.
- [x] Vague/bulk commits: tested sample, descriptive, model, bootstrap, sensitivity and provenance increments were individually committed and pushed.
- [x] Notebook checkpoints: ignore rules plus a tracked-file audit.
- [x] No branches: `analysis/descriptive-patterns`, `analysis/between-within`, and `analysis/robustness`; PRs preserve commits. This does not establish agreement on member contributions.

The PDF is an additional deliverable addressing prior feedback; the current assignment explicitly requires the website and main notebook. A proposal already completed by the team is not repeated here. Verification evidence for the publication items is recorded in `docs/publication-record.md`.
