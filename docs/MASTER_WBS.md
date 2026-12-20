# Master WBS — Novartis Breast Cancer Progression Prediction

## Status legend
NOT STARTED | READY | IN PROGRESS | REVIEW | REWORK | CLOSED | BLOCKED

## Work packages

| ID | Description | Deps | Status | Owner |
|---|---|---|---|---|
| WBS-0 | Repository & architecture assessment (Phase 0) | — | CLOSED | EM |
| WBS-1 | Module scaffolding + data protection (Phase 1) | WBS-0 | CLOSED | Developer |
| WBS-2 | Data audit pipeline + report (Phase 2) | WBS-1 | CLOSED | Developer |
| WBS-3 | Survival EDA + baseline Cox model (Phase 3) | WBS-2 | IN PROGRESS | Developer |
| WBS-4 | Feature engineering & longitudinal analysis (Phase 4) | WBS-3 | NOT STARTED | Developer |
| WBS-5 | Advanced models & domain-shift experiments (Phase 5) | WBS-4 | NOT STARTED | Developer |
| WBS-6 | Validation, comparison, ensemble (Phase 6) | WBS-5 | NOT STARTED | Developer |
| WBS-7 | Kaggle notebook & submission pipeline (Phase 7) | WBS-6 | NOT STARTED | Developer |
| WBS-8 | Final audit, docs, tests, commit & push (Phase 8) | WBS-7 | NOT STARTED | EM |

## Acceptance criteria (current)
WBS-3: Kaggle notebook runs end-to-end, produces submission.csv, CV C-index reported.