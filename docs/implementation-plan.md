# Implementation subsections

Each subsection uses a focused branch and reviewable PR. Commit one coherent change at a time, inspect its staged diff, run relevant checks, and push it before beginning the next increment. Do not invent historical commits, teammate authorship, or peer review. Preserve meaningful commits at merge time.

| Subsection | Branch | Deliverable / completion gate |
| --- | --- | --- |
| 1. Project foundation | chore/project-foundation | Research design, requirement checklist, documented layout, package scaffold, environment, initial Makefile |
| 2. Data snapshots | feat/data-snapshots | Frozen official inputs, provenance, checksums, data dictionaries, schema and coverage checks |
| 3. Event cleaning | feat/event-cleaning | Tested event definitions, deduplication, classifications, exclusion audit |
| 4. Geographic panel | feat/geographic-panel | Cached geographic matching, fixed tract assignment, tested tract-month panel and reconciled totals |
| 5. Descriptive analysis | analysis/descriptive-patterns | Coverage figures, aggregate maps, tract averages, monthly patterns |
| 6. Between/within analysis | analysis/between-within | Primary comparisons, uncertainty, coefficient contrast, meaningful calls adjustment |
| 7. Robustness | analysis/robustness | Quarterly, geographic-quality, influential-tract, and lagged checks |
| 8. Report and reflections | docs/report-reflections | Unified editable prose report, all authors, actual contributions and individual reflections |
| 9. Publication | build/publication | Quarto website/PDF, Binder, CI, Pages, licensing, complete reproduction instructions |
| 10. Submission audit | fix/submission-audit | Clean-checkout execution, deployed-site checks, complete feedback checklist |

## Subsection 1 increments

1. Record the research design, team, roadmap, deliverable checklist, and initial AI disclosure.
2. Establish one Python package and clear data/notebook/test/output locations; ignore checkpoints and transient files.
3. Add a pinned foundation environment, environment create/update automation, and honest initial build commands; verify available commands before pushing.

Subsections 1–4 are implemented, including source snapshots, event cleaning,
geographic preparation, the monthly panel, and data notebooks 01–02. The
remaining preparation work was completed on `feat/complete-data-preparation`
after Ted's source-snapshot PR. See `docs/handoffs/02-ted.md` for verified artifacts
and explicit limitations. Statistical analysis, final reporting/publication,
and personal reflections remain later work.

## Verification across later subsections

Unit tests must cover event counting, conflicting identifiers, missing dates, geographic boundaries, ambiguous locations, and missing-versus-zero months. Integration checks must reconcile panel totals. Synthetic data must recover known opposite between/within relationships, and bootstrap results must reproduce from the seed.

From a clean checkout, create and update the environment, run tests, execute all notebooks in dependency order, and build the website and PDF. Confirm report values match saved artifacts, all names are present, links work, Binder runs the notebooks, and Pages serves the website. Record unavailable external checks honestly.
