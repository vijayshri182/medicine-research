# Phase 25 — Prediction Diagnostics

## Executed (OOF predictions, frozen CoxPH)
- Horizons: 365d, 730d
- Monotonicity check (S(730)<=S(365) per patient): **0 violations** / 1146 patients.
- No NaN/inf produced by evaluation script; probabilities in [0,1].

## Summary (see artifacts/local/phase25/phase25_results.json)
Diagnostics include min/max/mean/median/q05/q95 and counts near 0/1 for each horizon.

## Interpretation
- Survival probabilities are numerically valid and time-monotonic.
- This does not establish calibration or clinical usefulness.