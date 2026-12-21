# Phase 23 Protocol — Survival Endpoint, Censoring and Validation Certification

## Objective
Certify endpoint/censoring/validation semantics and reconcile historical feature-count discrepancy. No model leaderboard search. No Kaggle submission.

## Safety
- Phase 19.4 frozen (`01fc2b8`) unchanged. Phase 20A/B/21/22 preserved.
- No paid compute. No Kaggle submission/upload. No patient-identifiable data in Git.

## Work performed
1. Feature-count reconciliation using Phase 21 script (7492c19) + Phase 21/22 executed result artifacts.
2. Endpoint/estimand certification from local data/code/docs.
3. Censoring/event-support audit from local train data.
4. Horizon support assessment from observed event/censoring/risk-set counts.
5. IPCW Brier utility implemented (`src/novartis_bc/validation/survival_metrics.py`) and synthetic-tested.
6. Validation design review (static/code evidence).
7. External data feasibility assessment (metadata-level, no downloads).

## Limits
- No local data dictionary confirming clinical endpoint origin/definition.
- No time-dependent AUC implemented.
- No external cohort validation.
- No Type 1 supervised validation.
