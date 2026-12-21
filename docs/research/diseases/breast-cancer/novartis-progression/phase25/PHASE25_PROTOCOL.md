# Phase 25 Protocol

## Objective
Compare frozen Phase 19.4 CoxPH survival probabilities against training-fold KM baseline using censoring-aware IPCW Brier at 365/730 days.

## Frozen settings (unchanged)
- CoxPH 140 features, penalizer=2.0, l1_ratio=0.0
- GroupKFold by USUBJID, 5 folds, seed=42
- Fold-contained preprocessing
- Training-fold-only censoring KM (IPCW Brier)

## Baselines
- A: Training-fold Kaplan-Meier survival at horizon (constant prediction per held-out patient). Primary baseline.
- B: No additional clinical baseline added (no leakage-safe simple clinical grouping justified/implemented).
- C: Null Cox not implemented.

## Metrics
- IPCW Brier (365/730d), C-index (ranking, separate)
- Delta = CoxPH_Brier - KM_Brier (negative = CoxPH better)
- Fold variability; descriptive OOF calibration; prediction diagnostics

## Not done
- No model refit/tuning. No recalibration. No Kaggle submission. No package installs. No bootstrap refit.
