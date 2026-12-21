# Phase 25 — Calibration Report

## Method (descriptive)
- Pooled out-of-fold predictions from 5-fold CV (frozen CoxPH).
- 5 quantile bins by predicted survival.
- Observed survival estimated by Kaplan-Meier within bin at horizon (descriptive; not fold-IPCW recalculated per bin).
- No model recalibration/refit.

## Results
See `artifacts/local/phase25/phase25_results.json` -> `calibration`.

## Caveats
- Pooled OOF bins mix folds; within-bin KM is descriptive.
- No calibration slope/intercept estimated (sample/method limits; would require defensible censoring-aware regression).
- No bootstrap confidence intervals for calibration.
- Raw event proportions were not used as observed survival.
- Small bins can be unstable; interpret as rough check only.