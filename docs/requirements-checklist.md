# Deliverable and feedback checklist

Source: [course instructions](../instructions.md). This checklist tracks evidence, not promises. Unchecked items are unfinished.

## Assignment deliverables

- [x] Record the team's agreed question and completed proposal status.
- [x] Record all four authors and contact information.
- [x] Use at least three BPD datasets in substantive analysis. Evidence: notebook 03 service-demand patterns; notebook 04 total-call adjusted stop/collision models; notebook 05 sensitivity checks.
- [x] Freeze data or reproducible subsets with provenance and checksums. Evidence: `data/raw/manifest.json`, `data/raw/README.md`, `make data-verify`.
- [x] Import separately defined, documented, tested Python functions. Evidence: source/coverage/event/geography/panel modules, unit tests, and executed notebooks 01–02.
- [x] Complete analysis notebooks 01–05 and saved figures/tables. Evidence: successful five-notebook fresh-kernel `make all`; `docs/analysis-artifacts.md`. Main narrative and About notebooks remain separate unfinished items.
- [ ] Provide one main report notebook with no significant computation.
- [x] Explain data assumptions, statistical justification, and limitations in notebooks 03–05 and `docs/analysis-artifacts.md`; carry these into the final report.
- [ ] Include actual contributions agreed upon by all members in an About notebook.
- [ ] Include a personal reflection from every member in that notebook.
- [x] Verify environment creation and updating from environment.yml. Evidence: real `make env` create and update runs with Miniforge conda 26.9.4 on macOS arm64 (Ted, `feat/data-snapshots`); updated analysis environment verified with pinned Matplotlib by Suvan.
- [x] Make all executes every implemented numbered notebook in dependency order with fresh kernels. Notebooks 01–05 execute successfully; report/About notebooks 06–07 remain to be written.
- [x] Set seeds for stochastic work. Evidence: seed 1592026, 2,000 tract-bootstrap replications per scenario, saved diagnostics and analysis manifest.
- [ ] Demonstrate meaningful commits, branches, and actual team collaboration.
- [x] Complete README setup, testing, execution, and automation instructions for the implemented analysis; publication/Binder instructions remain pending.
- [ ] State code/content licenses and preserve third-party data terms.
- [x] Exclude checkpoints, caches, environments, and accidental files from Git. Verified tracked-file audit.
- [ ] Verify Binder execution and display its badge in README and website.
- [ ] ai-documentation.txt will be supplied by Suvan; no file was added during data-preparation completion.
- [ ] Publish a Quarto-generated website on GitHub Pages.

## Project 2 feedback carried forward

- [ ] Missing reflection: all members supply authentic reflections.
- [x] Inconsistent comments: documented analysis functions with consistent sample/scaling assumptions, supported by tests.
- [x] Large code blocks: notebooks 03–05 use sectioned narrative and short analysis cells with imported model/bootstrap/sensitivity helpers.
- [x] Code/scripts confusion: one reusable package, separate analysis notebooks.
- [ ] No editable report: one authoritative editable main report notebook.
- [ ] Fragmented subreports: supporting analyses feed a unified narrative.
- [ ] Missing names: every author appears in HTML and PDF.
- [ ] Bullet-heavy report: report interpretation is written in paragraphs.
- [x] Vague/bulk commits: tested sample, descriptive, model, bootstrap, sensitivity and provenance increments were individually committed and pushed.
- [x] Notebook checkpoints: ignore rules plus a tracked-file audit.
- [x] No branches: `analysis/descriptive-patterns`, `analysis/between-within`, and `analysis/robustness`; PRs preserve commits. This does not establish agreement on member contributions.

The PDF is an additional deliverable addressing prior feedback; the current assignment explicitly requires the website and main notebook. A proposal already completed by the team is not repeated here.
