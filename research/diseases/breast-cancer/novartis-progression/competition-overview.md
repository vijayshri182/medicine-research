# Competition Overview

## Competition
Novartis - Breast Cancer Progression Prediction (Kaggle).

## Objective
Rank patients by relative risk of earlier disease progression using baseline clinical information and the first 99 days of treatment information.

## Targets
- `PROGRESS`: progression event indicator (1 = event, 0 = censored).
- `PROGRESSDAY`: progression or censoring time (days).

Higher prediction scores must indicate higher progression risk.

## Evaluation
Domain-Stratified Harrell's C-index. Exact stratification weighting and tie handling to be verified against official competition documentation (open question).

## Data
- Training: 1,146 patients, all `STUDYTYPE = 2`, with survival targets.
- Hidden test: ~920 patients (~574 `STUDYTYPE = 2`, ~346 `STUDYTYPE = 1`).
- Visible downloaded test: 6 synthetic placeholder patients. Never hardcode counts or IDs.
- Longitudinal tables: VS, ECOG, ECG, QS1, QS2, PriorMED, PriorRAD, PriorSUR (train/test), linked via `USUBJID`.

## Critical challenge
Training has no labelled `STUDYTYPE = 1` patients → domain-transfer problem. Type-2 validation performance does not establish type-1 performance.

## Constraints
- Kaggle Notebook execution; internet disabled.
- CPU/GPU runtime limit: 9 hours.
- Use dynamically discovered test files; support actual hidden cohort.
- Submission file named `submission.csv`, columns exactly `USUBJID,prediction`, one row per test patient, finite numeric predictions, preserve IDs/alignment.

## Data use
Follow Kaggle competition data-use restrictions. No patient re-identification, no inferring hidden outcomes, no publishing data.