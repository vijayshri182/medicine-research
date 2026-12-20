## Project
- Name: Medicine Research
- Root path: C:\Vijay_GitHub\medicine-research
- Primary repo/branch: medicine-research / main
- Current phase: Phase 2 (data audit) in progress after Phase 1 scaffolding
- Objective: Scientifically rigorous Novartis breast cancer progression prediction research module + Kaggle pipeline.

## Paths, Branches, Environments, Boundaries
- Repo paths: research/, src/, tests/, scripts/, notebooks/, docs/
- Active branch: main
- Data root (git-ignored): novartis-breastcancer/
- Safety boundaries: no competition data committed; no patient-level data; no clinical advice.

## User Decisions, Preferences, Authorization
- Git strategy: main only; no DEV branch.
- Approved module location: research/diseases/breast-cancer/novartis-progression/
- Approved code location: repo-root src/tests/notebooks.
- Approved Phase 1 as proposed.

## Completed Work
- Phase 0 assessment: docs/research/NOVARTIS_BREAST_CANCER_INITIAL_ARCHITECTURE_ASSESSMENT.md
- Phase 1: scaffolding, .gitignore update, requirements.txt, module docs, .opencode memory.
- Phase 2 (partial): data loader, schema validator, missing helpers, audit pipeline, aggregation, validation metrics/leakage/submission validator, tests (26 pass), data-quality report generated.

## Important Files, Implementation Decisions, Test Commands, Results
- Files: src/novartis_bc/*, tests/*, scripts/run_data_audit.py, pytest.ini
- Test command: python -m pytest (26 passed)
- Audit command: python scripts/run_data_audit.py --data-root novartis-breastcancer --split train --out ...
- Audit results: train 1146 rows, 1146 patients, 606 events/540 censored; 204 columns with missing; 60 all-zero/all-blank.

## Known Defects, Failed Approaches, Root Causes, Blockers
- Local environment lacks pandas/numpy/sklearn; code is stdlib-first for audit/validation. ML phases need Kaggle runtime or local venv.
- Domain-stratified C-index weighting assumption (pairs weighting) to verify against official metric.

## Current State and Next Actionable Task
- Current state: Phase 2 audit complete for train+test (placeholder). Tests pass.
- Next action: Phase 3 survival EDA + baseline Cox model in Kaggle; or extend local feature engineering. Also verify metric weighting.

## Artifacts and Source-of-Truth References
- Assessment: docs/research/NOVARTIS_BREAST_CANCER_INITIAL_ARCHITECTURE_ASSESSMENT.md
- Data quality report: research/diseases/breast-cancer/novartis-progression/data-quality-report.md

## Inspection Index
| Path | Purpose | Last inspected revision/hash | Findings | Reread triggers |
|---|---|---|---|---|
| novartis-breastcancer/train.csv | baseline train | 2026-12-20 | 1146 rows, all studytype 2 | schema change |
| src/novartis_bc/data/loader.py | data loading | 2026-12-20 | stdlib csv | API change |
| tests/ | automated tests | 2026-12-20 | 26 pass | code change |

## Durable Decisions
- Module location and code location approved.
- .gitignore excludes competition data and artifacts.

## Mutable State Recheck Triggers
- Recheck data root contents if files change.
- Recheck git status before commits.

## Latest Session Handoff
- Date/time: 2026-12-20
- What changed: Phase 0 assessment, Phase 1 scaffolding, Phase 2 audit pipeline + tests + report.
- Verified / not verified: 26 tests pass; data audit generated; ML not yet implemented.
- Tests/operational results: pytest 26 passed.
- Files/artifacts affected: listed above.
- Decisions/blockers: none blocking.
- Next concrete action: Phase 3 survival baseline model in Kaggle; verify metric weighting.
- Proposed vs completed / simulated vs real: audit is real on actual data.