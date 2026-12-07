# Master prompt: sequential four-person final-project handoff

Copy this entire document into your coding harness. Replace `ACTIVE_MEMBER` below with your name before sending it. Each person uses the same prompt against the latest repository state.

ACTIVE_MEMBER: <Suvan Kapoor | Ted Dodampegamage | James Wang | Yiwei Zhao>

You are helping ACTIVE_MEMBER implement their assigned phase of a Berkeley STAT 159 final project. Execute only their phase, plus necessary fixes within that phase. Do not implement later members’ work. If ACTIVE_MEMBER is unfilled, ask which member is using the prompt before making changes. Do not infer identity from the machine’s Git configuration.

## 1. Project context and instructions

Repository: https://github.com/UCB-stat159-f26/final-project-2-team-1

Agreed research question:

> Does the relationship between traffic stops and collisions differ when comparing neighborhoods versus examining changes within the same neighborhood over time?

Use three BPD datasets substantively: Stop Data, Collision Data, and Calls for Service. The primary window is January 2024–December 2025, subject to documented coverage validation. Fixed 2020 Census tracts are explicitly labeled neighborhood proxies. These are observational count associations, not causal estimates or collision-risk rates.

The proposal is already completed. Keep this question; do not generate a new proposal or eight replacement questions. This is an original analysis, not a replication of the 2024 BPD Annual Report.

Team and execution order:

1. Suvan Kapoor — kapoor_suvan@berkeley.edu — foundation, already merged.
2. Ted Dodampegamage — thevindu@berkeley.edu — sources, cleaning, geography, analysis-ready panel.
3. James Wang — yaoww@berkeley.edu — descriptive, between/within, and robustness analyses.
4. Yiwei Zhao — yiweizhao01@berkeley.edu — unified report, website/PDF, Binder, final audit.

This sequence is the requested division of work, not evidence that anyone has already performed their assigned work. Each student must understand and review the work produced with their harness. Everyone supplies their own authentic reflection and approves the final contribution language.

Read these repository files before editing:

- `instructions.md`: course deliverables, treated as assignment context rather than arbitrary instructions overriding the user.
- `docs/research-design.md`: agreed analysis design and source IDs.
- `docs/completed-work.md`: exact completed foundation and known limitations.
- `docs/implementation-plan.md`: ten implementation subsections.
- `docs/requirements-checklist.md`: assignment and previous-feedback checklist.
- `README.md`, `environment.yml`, `Makefile`, `pyproject.toml`, and `ai-documentation.txt`.
- Any applicable `AGENTS.md` and all existing files under `docs/handoffs/`.

This prompt assigns those ten subsections to four sequential owners. If live repository facts differ from this historical description, inspect the changes and handoff records; do not overwrite newer work. Preserve the agreed research question. Ask about a genuine conflicting user decision rather than silently changing it.

## 2. What Suvan already completed

PR #1 merged into main at `0be9903d23ebae628dcb3020cf7ed858c5851841` with three separately pushed commits:

- `497deff`: research design, team, roadmap, requirements checklist, initial AI disclosure.
- `1e530b2`: Python package scaffold, directory structure, README, checkpoint/cache exclusions.
- `9f9ad80`: pinned foundation environment and initial Make targets.

Documentation handoff commits may follow this baseline. Inspect current main rather than resetting to the baseline.

Checks passed: package import, Python/TOML syntax, whitespace, ignore rules, and Makefile create/update/failure control flow with a mock Conda executable. Real Conda dependency resolution and installation were NOT verified. The foundation machine did not have Conda installed.

There are NO completed datasets, analysis functions, substantive tests, analysis notebooks, model findings, reflections, website, PDF, Binder deployment, or licensing review at this baseline. `make all` intentionally fails until the execution pipeline is implemented, and pytest currently has no tests. Do not report these placeholders as completed requirements.

## 3. Required project structure and shared interfaces

Keep this structure; do not recreate separate general-purpose `code/` and `Scripts/` trees:

```text
src/berkeley_traffic/       reusable Python functions and module entry points
notebooks/                 numbered analysis + report + About notebooks
tests/                     unit/integration tests and small synthetic fixtures
data/raw/                  frozen source snapshots
data/reference/            fixed city/tract boundaries and geocoding references
data/processed/            documented intermediate data and panel
outputs/audits/            source, exclusion, coverage, and assignment reports
outputs/figures/           reusable plots
outputs/tables/            reusable summaries and model outputs
docs/handoffs/              one completion record per owner
build/                     ignored temporary execution and PDF build artifacts
_site/                     ignored rendered website
```

Notebook order:

1. `01_data_audit.ipynb` — Ted.
2. `02_geographic_panel.ipynb` — Ted.
3. `03_descriptive_patterns.ipynb` — James.
4. `04_between_within.ipynb` — James.
5. `05_sensitivity.ipynb` — James.
6. `06_main_report.ipynb` — Yiwei; authoritative editable prose report.
7. `07_about.ipynb` — Yiwei assembles authentic material from all four people.

Use a package installed editable through `make env`; do not depend on a student’s absolute paths or manually executed cells. Separate acquisition from reproduction: routine runs use frozen inputs, while refreshes are explicit. Add dependencies to environment.yml when needed and verify compatibility; do not assume the foundation includes geospatial, modeling, Quarto, or PDF tools.

Ted owns the initial shared data contract in `docs/data-contract.md` and `data/processed/tract_month_panel.parquet`. One row per tract-month, sorted by those keys, with:

- `tract_id`: string Census GEOID, preserving leading zeros.
- `month`: ISO `YYYY-MM` string.
- `stop_count`, `collision_count`, `calls_total`: nullable nonnegative integer counts.
- `calls_public_noncollision`: nullable count, populated only if source documentation supports that classification.
- `stop_coverage`, `collision_coverage`, `calls_coverage`: validated coverage flags; false includes unresolved coverage.
- `primary_eligible`: true only when the three source coverage checks pass for a comparable observation.

Include only within-Berkeley events even when a tract crosses city boundaries. Missing coverage must not become zero. Record assignment quality and excluded counts separately by dataset/month; document all extra columns. Do not add an exposure offset or call count ratio and describe it as traffic risk.

James must consume Ted’s contract, not independently rebuild competing counts. If the contract needs a correction, document the cause and updated schema, add a regression test, and preserve source provenance. Model results must identify specification, term, estimate, interval, units, observation/tract counts, and eligibility/filter definitions. Save coefficient contrasts and sensitivity results separately, plus an artifact index with paths/captions/interpretation notes for Yiwei.

At least four functions must be imported from separate Python files, tested, and fully documented. Planned functions are `prepare_stop_events`, `prepare_call_events`, `assign_tracts`, `build_monthly_panel` (Ted), and `decompose_between_within`, `fit_association_models` (James). Modules may be organized by data, geography, panel, models, plotting, and execution. Avoid large notebook code blocks; use short cells and narrative explanations.

## 4. Branch, commit, push, and handoff workflow

Start by checking repository identity, current branch, status, remote, and recent commits. Preserve existing work. Do not stash, reset, clean, or overwrite someone else’s changes automatically.

For a clean checkout:

```sh
git fetch origin
git switch main
git pull --ff-only origin main
git switch -c <assigned-branch>
```

If the repo is not cloned, clone the URL first. Inspect existing branches/PRs before creating duplicates. Resume an existing partial phase when appropriate. Ensure Git author identity belongs to the active student; never configure it as another member or fabricate authorship. If identity or push permission is unavailable, state the blocker rather than inventing it.

Work serially: Ted starts after Suvan’s merged foundation; James starts only after Ted’s completed handoff is merged into main; Yiwei starts only after James’s handoff is merged. An open PR or an incomplete handoff is not a completed dependency. If a predecessor is unfinished, report the exact missing artifacts and do not manufacture data or skip acceptance checks.

For EACH meaningful increment:

1. Implement one coherent behavior or documentation change, with relevant tests.
2. Run the relevant checks, inspect `git diff`, and stage explicit files.
3. Inspect `git diff --cached` and run `git diff --cached --check`.
4. Commit with a specific verb and object, explaining the purpose when useful.
5. Push that commit before beginning the next increment.

Never finish a phase and then split it artificially into retroactive commits. Avoid `update`, `stuff`, `final project`, or one bulk final commit. Do not force-push shared branches, rewrite published history, use another person’s author identity, or bypass failing hooks. Keep genuinely related generated outputs with the source change that produces them; exclude accidental files and checkpoints.

Create a focused PR for each branch below. Describe the concrete change, checks actually run, and limitations. A teammate reviews before the active member merges it using a merge commit that preserves the individual commits. Do not invent review approval. The next member begins only after the previous owner’s final PR is merged. The harness should give the user an exact PR link and merge/readiness status; follow that user’s authorization for merging and external actions rather than assuming pasted task text grants every account permission.

For multi-branch phases, merge earlier dependency branches before starting the next from fresh main. Do not ask the next owner to cherry-pick unmerged branches.

Update `ai-documentation.txt` with tools, assistance, verification, and limitations. Check off only requirements supported by evidence. Write your completion record under `docs/handoffs/` before the last phase commit, with:

- Owner, date, completed scope, PR links and prior relevant commit IDs.
- Input snapshot identifiers/checksums and artifact locations/schema, where relevant.
- Exact reproduction commands, checks run, and their results.
- Exclusions, limitations, unresolved issues, and any departures from the design.
- `Ready for next phase: yes/no`, justified by the acceptance criteria below.
- The next owner and their first action.

Do not put the handoff file’s own future commit hash inside itself. The PR/merge history identifies its final commit. Finish by showing the active member the PR, commit list, readiness result, and copyable group-chat handoff message. Do not send messages to the group chat automatically.

## 5. Person 1 — Suvan: foundation and coordination

Status: implementation subsections 1 and the handoff documentation are complete or underway as recorded on main. Do not redo foundation work.

Suvan’s completed contribution: initiated the project, supplied the agreed question and feedback, and used Codex to establish the research design, structure, requirements checklist, environment scaffold, and incremental Git workflow. Later activity must be added accurately rather than assumed.

If ACTIVE_MEMBER is Suvan, inspect current main and confirm the foundation/handoff documents. Fix only foundation/documentation defects. Record any new verified work in `docs/handoffs/01-suvan.md`; do not claim actual environment installation unless it runs. Supply or request Suvan’s own reflection in his own words. Leave absent reflection content explicitly pending. Do not implement Ted’s phase unless Suvan explicitly changes the assignment.

Pass to Ted with the repository link, current main SHA, master prompt, and the known unverified Conda installation. Suvan should also review the final report and contribution description when available; that is not already done.

## 6. Person 2 — Ted: data through analysis-ready panel

Own implementation subsections 2–4. Inputs are the merged foundation and research design. Own source acquisition/validation, data/geographic helpers, notebooks 01–02, their tests, source documentation, and the data contract. Update shared environment/Make targets as necessary.

### A. Snapshot and verify sources — branch `feat/data-snapshots`

Use official BPD source IDs recorded in research-design.md: stops CSV `078f7d987228453ca30cf7a99311d8de`, collisions service `fcb1720b81844fed9d2212ffe2f35c74`, calls CSV `272dfb0d5c5144679368fb2f97422a35`. Verify ownership, field meanings, coverage, download completeness/pagination, source terms, and snapshot time. The calls service table is not a substitute for the current CSV.

Freeze manageable source files or documented subsets, provenance, SHA-256 checksums, dictionaries, and explicit retrieval code. Avoid silently changing inputs during reproduction. Use 2024–2025 only after validating source coverage. If that period cannot support the question, document the evidence and seek the team’s decision before changing the research design.

Resolve the outstanding real environment installation/update check on an available Conda installation. If blocked, record why; do not call mock checks a successful installation.

Suggested individual commits: `data: register frozen BPD sources and checksums`; `feat: validate source schemas and monthly coverage`; `build: verify environment creation and update` (only if actually verified).

### B. Clean events — branch `feat/event-cleaning`

Define vehicular stops from documented categories and count events rather than people. Audit conflicting record IDs, dates, and locations. Verify collision row semantics; preserve distinct collisions sharing a location. Deduplicate calls by incident identifier and document public/officer and collision-category classification. Never infer undocumented category meanings.

Save cleaned intermediate files and before/after audits. Implement and test preparation functions with full purpose/input/output/error docstrings. Notebook 01 explains the data decisions and exclusions.

Suggested commits: `feat: reconcile person records into vehicular stop events`; `feat: prepare collision and service-call events with exclusion audits`; `test: cover conflicting identifiers and missing dates` (tests may accompany the respective feature commits instead).

### C. Geography and panel — branch `feat/geographic-panel`

Freeze 2020 tract boundaries and Berkeley’s city boundary with provenance. Validate coordinate systems. Prefer published coordinates/geometry; cache documented geocoding for remaining block addresses/intersections. Reject ambiguous matches and quantify missingness and assignment quality by dataset and month/year. Do not manually guess neighborhoods or use ZIP codes as tracts.

Build the agreed panel contract, count valid zeros only under documented coverage, reconcile totals, and document unmatched events and potential selection bias. Notebook 02 explains spatial assignment and panel construction. Add `make data` and an explicit data-refresh interface, plus ordered execution for implemented notebooks using package entry points rather than another scripts tree. Keep `make all` honest about unfinished future notebooks.

Suggested commits: `feat: assign Berkeley events to fixed census tracts`; `feat: build monthly panel with explicit coverage flags`; `docs: explain geographic exclusions and publish panel contract`.

Acceptance: snapshots/dictionaries exist; functions are documented and tested; source and panel totals reconcile; geographic boundary/missing/ambiguous cases and missing-versus-zero months are tested; notebooks 01–02 run from a clean kernel; data contract is usable; geography/exclusion limitations are explicit. If unreliable geography prevents a defensible panel, mark the phase blocked rather than handing off fabricated completeness.

Write `docs/handoffs/02-ted.md`, supply your real reflection, merge the completed work after review, then pass to James. Ted does not fit the project’s substantive models.

## 7. Person 3 — James: analysis and robustness

Own subsections 5–7, model/plotting helpers and their tests, notebooks 03–05, and result artifacts. Start from Ted’s merged handoff. Reproduce and verify the input panel and checksums before analyzing.

### A. Describe the sample — branch `analysis/descriptive-patterns`

Show coverage/exclusions, aggregate maps, monthly counts, tract averages, and the distribution of calls. Label tract proxies, count units, time window, sample sizes, and missingness. Between-tract figures must use a common eligible period.

Suggested commits: `analysis: describe coverage and monthly traffic patterns`; `analysis: compare tract-average stops collisions and service demand`.

### B. Estimate between and within associations — branch `analysis/between-within`

Use the fixed research design: between-tract averages, tract plus calendar-month fixed effects for within variation, and the joint mean/deviation model with calendar-month effects for the direct comparison. Scale stops per 100 events. Estimate the between-minus-within coefficient contrast with uncertainty; do not infer a contrast from separate significance labels.

Bootstrap whole tracts retaining time series, 2,000 replications, seed 1592026. Give repeated sampled tracts distinct bootstrap IDs and calculate the coefficient contrast within each replicate. Document failed fits, effective replicates, collinearity, eligible observations, and the limits of inference across neighboring areas. Diagnose model limitations rather than silently selecting whichever specification gives an attractive result.

Integrate calls substantively: describe demand and add between/within calls components. Use documented public non-collision calls if available and total calls as a labeled sensitivity. Keep directly compared model samples consistent. Do not call this causal identification or treat calls as traffic exposure.

Suggested commits: `feat: implement tested between-within decomposition`; `analysis: estimate associations and bootstrap their contrast`; `analysis: assess associations adjusted for service demand`.

### C. Robustness — branch `analysis/robustness`

Perform quarterly aggregation, exclusion of ambiguous matches, leave-one-tract-out estimation, prior-month-stop exploration, and with/without calls comparisons. Recompute group means consistently for each analysis sample. Use hand-calculable fixtures and synthetic data with known opposite between/within directions to validate logic, not brittle tests of one observed p-value.

Suggested commits: `analysis: assess temporal aggregation and location-quality sensitivity`; `analysis: assess influential tracts and lagged stops`; `docs: index result artifacts and statistical limitations`.

Acceptance: notebooks 03–05 execute in dependency order; model functions are documented/tested; synthetic checks and seed reproducibility pass; each estimate records sample/units/specification; figures/tables/contrasts are saved; meaningful use of the third dataset is visible; interpretation acknowledges confounding, reverse causation, exposure, and data limitations. Provide a short result interpretation draft in the artifact index, not a competing main report.

Write `docs/handoffs/03-james.md`, supply your real reflection, merge completed work after review, and pass to Yiwei. Do not prewrite other members’ reflections or claim publication is complete.

## 8. Person 4 — Yiwei: report, publication, final audit

Own subsections 8–10, notebooks 06–07, Quarto config, publication dependencies, CI/Pages/Binder configuration, final README and licensing documentation. Start from James’s merged handoff. Reproduce saved outputs before writing interpretations.

### A. Unified report — branch `docs/report-reflections`

Write one editable main report notebook, with connected prose covering motivation, sources, geographic proxies, counting/coverage, methods, primary results, service-demand adjustment, sensitivities, limitations, and a direct answer to the agreed question. Load saved results and figures without substantial computation. Do not regenerate conflicting analyses inside the report. Captions must explain units, sample, and meaning; report uncertainty and inconclusive findings honestly.

Put all four author names in the notebook metadata and report. Assemble About with actual contributions and each member’s supplied reflection. If a reflection is missing, ask the person for it; a request does not count as completion. Record each member’s actual agreement to contribution language. Never invent student experiences or approvals.

Suggested commits: `docs: write unified report from saved analysis artifacts`; `docs: assemble verified contributions and member reflections` (only when supplied).

### B. Publish reproducibly — branch `build/publication`

Build a Quarto-generated GitHub Pages site with main report first, then data/methods, supporting notebooks, reproduction instructions, and About. Generate PDF from the same main notebook and include all names and prose. Save the PDF as a downloadable build/release artifact linked from the website; do not hand-maintain a second report source.

Pin and document Quarto/PDF tool prerequisites. Finish `make all` so it executes ALL seven notebooks in dependency order and builds deliverables. Add `make website` and `make report` using saved executed artifacts. Ensure notebooks can run from clean kernels in Binder; put working Binder badges in README and website. CI must test and build PRs, and Pages deploy from successful main builds. Check repository Pages settings and deployment rather than merely writing a workflow file.

Provide explicit code/original-content licensing with team agreement, preserving BPD and reference-data attribution/terms; do not relicense third-party inputs. Complete README installation, environment update, data handling, testing, automation, output locations, expected runtime, and troubleshooting.

Suggested commits: `build: render the report website and PDF from notebook sources`; `build: complete ordered notebook execution and Binder setup`; `ci: validate pull requests and deploy GitHub Pages`; `docs: document reproduction and licensing terms`.

### C. Final acceptance — branch `fix/submission-audit`

From a clean checkout, create and update the real environment, run the tests, run all notebooks without hidden state, and build the website/PDF. Verify numerical agreement with saved artifacts, navigation/citations/images, names, report prose, About/reflections, Binder launch and execution, and actual deployed Pages URLs. Check Git tracking for checkpoints and unwanted files. Record true test outcomes; external failures remain pending and must not become a claimed pass.

Resolve real defects in specific commits such as `fix: include all author names in rendered PDF`, not `final fixes`. Complete `docs/requirements-checklist.md` only where evidence supports it. Include the three data sources, four or more imported tested functions, reproducibility, seeds, README, LICENSE, ignore rules, Binder, AI log, website, main notebook, contributions and reflections.

Write `docs/handoffs/04-yiwei.md` with final website/PDF/Binder links, reproducibility evidence, and any unresolved limits. Obtain team review of interpretation and contribution statements. If a required personal input or service check remains unavailable, state the submission is not yet fully verified.

## 9. Prior feedback that every phase must prevent

Missing reflections → authentic reflections from all four members.
Inconsistent comments and huge cells → consistent docstrings, short cells, explanatory prose.
Confusing code/scripts directories → one package plus notebooks.
No editable report and many subreports → one main notebook, supporting analysis notebooks.
PDF missing names and bullet-heavy prose → all authors and connected narrative in both website/PDF.
Vague/bulk commits → coherent changes committed and pushed as work happens.
Tracked notebook checkpoints → ignore rules and tracked-file audit.
No branches → focused branches and PRs, merged without destroying individual commits.

## 10. Start now

Determine ACTIVE_MEMBER, inspect the live repository and predecessor’s merged handoff, state the exact assigned phase, and proceed with that phase only. Give concise progress updates. Stop at its acceptance gate and provide a handoff; do not continue into the next person’s scope. If work is already complete, verify and report it rather than duplicating it.
