# Deliverable and feedback checklist

Source: [course instructions](../instructions.md). This checklist tracks evidence, not promises. Unchecked items are unfinished.

## Assignment deliverables

- [x] Record the team's agreed question and completed proposal status.
- [x] Record all four authors and contact information.
- [ ] Use at least three BPD datasets in substantive analysis.
- [x] Freeze data or reproducible subsets with provenance and checksums. Evidence: `data/raw/manifest.json`, `data/raw/README.md`, `make data-verify`.
- [x] Import separately defined, documented, tested Python functions. Evidence: source/coverage/event/geography/panel modules, unit tests, and executed notebooks 01–02.
- [ ] Complete all analysis notebooks and figures; data notebooks 01–02 and intermediate artifacts are implemented.
- [ ] Provide one main report notebook with no significant computation.
- [ ] Explain data assumptions, statistical justification, and limitations.
- [ ] Include actual contributions agreed upon by all members in an About notebook.
- [ ] Include a personal reflection from every member in that notebook.
- [x] Verify environment creation and updating from environment.yml. Evidence: real `make env` create and update runs with Miniforge conda 26.9.4 on macOS arm64 (Ted, `feat/data-snapshots`).
- [x] Make all executes every implemented numbered notebook in dependency order with fresh kernels. The five later analysis/report/About notebooks remain to be written.
- [ ] Set seeds for stochastic work.
- [ ] Demonstrate meaningful commits, branches, and actual team collaboration.
- [ ] Complete README setup, testing, execution, and automation instructions.
- [ ] State code/content licenses and preserve third-party data terms.
- [x] Exclude checkpoints, caches, environments, and accidental files from Git. Verified tracked-file audit.
- [ ] Verify Binder execution and display its badge in README and website.
- [ ] ai-documentation.txt will be supplied by Suvan; no file was added during data-preparation completion.
- [ ] Publish a Quarto-generated website on GitHub Pages.

## Project 2 feedback carried forward

- [ ] Missing reflection: all members supply authentic reflections.
- [ ] Inconsistent comments: consistent docstrings, names, and assumption comments.
- [ ] Large code blocks: short cells, narrative explanations, imported helpers.
- [x] Code/scripts confusion: one reusable package, separate analysis notebooks.
- [ ] No editable report: one authoritative editable main report notebook.
- [ ] Fragmented subreports: supporting analyses feed a unified narrative.
- [ ] Missing names: every author appears in HTML and PDF.
- [ ] Bullet-heavy report: report interpretation is written in paragraphs.
- [ ] Vague/bulk commits: specific, coherent increments pushed during development.
- [x] Notebook checkpoints: ignore rules plus a tracked-file audit.
- [ ] No branches: focused branches and PRs preserving meaningful commits.

The PDF is an additional deliverable addressing prior feedback; the current assignment explicitly requires the website and main notebook. A proposal already completed by the team is not repeated here.
