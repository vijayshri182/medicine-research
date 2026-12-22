# Phase 27 — Full-Pipeline Bootstrap Design

## Design (EXECUTED)
- Estimand: approximate training+evaluation sampling uncertainty of delta Brier (CoxPH-KM) under patient-level OOB resampling.
- Replicates: 200 requested, 200 succeeded, 0 failed. Seed=42.
- Per replicate: sample 1146 patient IDs with replacement -> unique in-bag + counts (weights); OOB = unsampled patients (held-out). No original-patient overlap.
- Refit per replicate: preprocessing (in-bag fit, unweighted limitation), CoxPH with bootstrap weights (`weights_col`), KM with weights, censoring KM on in-bag (for IPCW).
- Evaluate on OOB only. Paired CoxPH/KM delta Brier at 365/730d.

## Why not identical to CV estimand
OOB holdout is ~36.8% by expectation, not 5-fold CV. This is a different but defensible resampling estimand.

## Limitations
- Not a 5-fold CV nested bootstrap.
- Preprocessing fit unweighted (medians/category maps).
- Does not capture external-cohort/generalisation uncertainty.
- CIs are percentile bootstrap of this OOB estimand.