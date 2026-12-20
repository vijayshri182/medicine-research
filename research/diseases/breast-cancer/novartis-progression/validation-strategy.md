# Validation Strategy

## Splits
Patient-level GroupKFold (5 folds) by USUBJID. No record-level leakage. Reproducible seeds.

## Metric
Harrell's C-index (higher risk → higher score). Domain-stratified C-index = 0.5*C(STUDYTYPE=1) + 0.5*C(STUDYTYPE=2) per official Kaggle specification (equal domain weighting). Implemented in `src/novartis_bc/validation/metrics.py`. Verified via official competition overview.

## STUDYTYPE 1 gap
Training has no labelled type-1 patients. CV metrics are type-2 only. Type-1 performance cannot be claimed. Domain-shift analysis (distribution only) in `domain-shift.md`.

## Uncertainty
Report mean ± std across folds; bootstrap CI where feasible.

## Overfitting controls
Regularization (Cox penalizer), feature ablation, comparison of baseline vs engineered features.