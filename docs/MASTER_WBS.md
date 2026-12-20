# Master WBS — Novartis Breast Cancer Progression Prediction

## Status legend
NOT STARTED | READY | IN PROGRESS | REVIEW | REWORK | CLOSED | BLOCKED

## Work packages

| ID | Description | Deps | Status | Owner |
|---|---|---|---|---|
| WBS-0 | Repository & architecture assessment (Phase 0) | — | CLOSED | EM |
| WBS-1 | Module scaffolding + data protection (Phase 1) | WBS-0 | CLOSED | Developer |
| WBS-2 | Data audit pipeline + report (Phase 2) | WBS-1 | CLOSED | Developer |
| WBS-3 | Survival EDA + baseline Cox model (Phase 3) | WBS-2 | CLOSED | Developer |
| WBS-4 | Feature engineering & longitudinal analysis (Phase 4) | WBS-3 | CLOSED | Developer |
| WBS-5 | Advanced models & domain-shift experiments (Phase 5) | WBS-4 | CLOSED | Developer |
| WBS-6 | Validation, comparison, ensemble (Phase 6) | WBS-5 | CLOSED | Developer |
| WBS-7 | Kaggle notebook & submission pipeline (Phase 7) | WBS-6 | READY (execution pending) | Developer |
| WBS-8 | Final audit, docs, tests, commit & push (Phase 8) | WBS-7 | IN PROGRESS | EM |
| WBS-9 | Kaggle execution & metric verification (external) | WBS-7 | BLOCKED — USER AUTHORIZATION | EM |

## Acceptance criteria (current)
WBS-3: Kaggle notebook runs end-to-end, produces submission.csv, CV C-index reported.

## Remediation (architecture review) - final
- Metric corrected to equal domain weighting (0.5*C1 + 0.5*C2); inputs validated; missing/unexpected domain tests added; single-domain no longer silent.
- Risk direction corrected: scikit-survival predict() used directly (higher = higher risk); negation removed.
- Notebooks fail clearly if no valid survival model; regression surrogates labeled experimental.
- Imputation/encoding moved inside CV folds (shared preprocessing module with tests); notebooks fit cat maps per fold.
- Day-99 edge-case tests added.
- Feature parity static + synthetic tests added.
- Kaggle execution remains pending (WBS-9). Engineering validation complete; type-1 generalization not validated.
- Kaggle integration (generic client + Novartis workflow + CLI + mocked tests) added; auth/access verification requires configured credentials. No leaderboard submission.
- Local-first execution added (shared pipeline + local runner + experiment records). Baseline local experiment executed (Cox CV type-2-only 0.5776 +/- 0.025, 5 folds, 287 features, 30.9s; submission validated). Kaggle remains optional backend.
