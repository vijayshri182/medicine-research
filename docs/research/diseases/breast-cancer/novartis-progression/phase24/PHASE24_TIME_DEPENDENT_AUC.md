# Phase 24 — Time-Dependent AUC

## Status
**BLOCKED (not implemented).**

## Reason
- scikit-survival (`sksurv.metrics.cumulative_dynamic_auc`) not installed; no environment-altering install performed.
- Implementing a trustworthy IPCW time-dependent AUC from scratch requires careful handling of censoring weights, ties, and estimator choice (Uno vs Heagerty/Zheng) and independent validation.
- Phase 24 prioritized mathematically validated IPCW Brier and source recovery.

## Requirements if implemented later
- Fixed horizons (365/730) with event/censoring support.
- Training-fold-only censoring estimate.
- No test labels / no fold leakage.
- Independent validation against established library on synthetic data.
- Explicit estimator definition and assumptions.