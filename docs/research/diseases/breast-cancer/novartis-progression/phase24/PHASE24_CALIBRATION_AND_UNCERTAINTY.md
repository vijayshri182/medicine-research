# Phase 24 — Calibration and Uncertainty

## Executed
- Fold-level IPCW Brier at 365/730 days for frozen CoxPH (5 folds, GroupKFold by USUBJID).
- Uncertainty reported as fold mean/std (descriptive). Not treated as independent clinical studies.

## Not executed / limited
- Calibration plot (predicted vs observed survival) not generated as committed figure.
- Calibration slope/intercept not estimated (would need appropriate survival calibration method).
- No bootstrap confidence intervals.
- No time-dependent AUC.

## Interpretation
- Brier provides a censoring-aware probability-error summary; it does not by itself prove clinical calibration.
- Fold variability is modest but sample is single Type 2 cohort (n=1146); generalization uncertain.
- Do not confuse C-index (ranking), Brier (probability error), and clinical usefulness.