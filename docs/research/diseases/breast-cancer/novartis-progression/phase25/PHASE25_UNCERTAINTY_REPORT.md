# Phase 25 — Uncertainty Report

## Executed
- Fold-level paired deltas (CoxPH Brier - KM Brier) across 5 GroupKFold folds.
- Reported mean/std/min/max of fold deltas.

## Results
- 365d deltas: mean -0.001582, std 0.001002, all 5 folds negative.
- 730d deltas: mean -0.004699, std 0.003715, 4/5 folds negative.

## Limitations
- 5 folds are not independent clinical studies; fold std is descriptive, not a valid clinical CI.
- No patient-level refit bootstrap performed (runtime/cost/complexity constraint). A fixed-prediction OOF bootstrap would not refit training-dependent components and was not used as a primary claim.
- No confidence intervals claimed as statistically rigorous.

## Blocked/proposed
- Proper patient-level bootstrap with refit of CoxPH + KM + censoring KM per resample (proposed if approved/needed).