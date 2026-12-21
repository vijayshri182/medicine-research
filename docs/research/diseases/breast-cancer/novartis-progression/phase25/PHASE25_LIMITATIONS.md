# Phase 25 — Limitations

- Small Brier improvement over KM baseline; not statistically/clinically proven.
- Calibration descriptive only (pooled OOF bins, within-bin KM). No calibration slope/intercept/bootstrap.
- Uncertainty limited to fold variability (5 folds, not independent studies). No refit bootstrap.
- Time-dependent AUC blocked (no sksurv).
- Endpoint/censoring clinically certified only at dataset-documentation level; protocol criteria/death handling unresolved.
- Type 2 supervised only (n=1146). Type 1 unvalidated.
- No external validation.
- Frozen model not changed; no recalibration.