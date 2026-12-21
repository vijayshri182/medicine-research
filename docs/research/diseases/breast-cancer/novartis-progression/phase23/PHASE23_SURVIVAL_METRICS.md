# Phase 23 — Survival Metrics Feasibility/Implementation

## Implemented (code)
- `src/novartis_bc/validation/survival_metrics.py`
  - `ipcw_brier_score(...)`: IPCW Brier score at fixed horizon.
  - Censoring survival `G(t)=P(C>t)` estimated by KM on training-fold data only.
  - Excludes observations censored before horizon; weights events before horizon by `1/G(T_i)` and at-risk-beyond-horizon by `1/G(h)`.
  - Returns support diagnostics (n, events_before, censored_before, at_risk_at, weight min/max, supported flag).

## Tests (executed)
- `tests/test_phase23_survival_metrics.py` (synthetic data):
  - perfect prediction gives near-zero Brier
  - good prediction beats bad prediction under censoring
  - empty/unsupported case handled
- Full suite passes (exit 0).

## Feasibility on this dataset
- IPCW Brier: **feasible for research** at 365d/730d with fold-contained censoring model and weight diagnostics; requires predicted survival probabilities `S(h|x)`.
- Time-dependent Brier across many horizons: feasible in principle; not fully executed as a pipeline report in Phase 23.
- Time-dependent AUC: **partially feasible** but not implemented in this phase (needs IPCW concordance/AUC estimator and careful tie handling).
- Calibration of absolute survival probabilities: **limited** — current CoxPH can output survival probabilities, but calibration claims require horizon-specific evaluation and external/support checks; risk-quantile event-rate plots are not probability calibration.

## Not claimed
- No clinical calibration claim.
- No time-dependent AUC claim.
- No external validation metric claim.
