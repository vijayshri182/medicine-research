# Phase 26 — IPCW Independent Validation

## Status
PARTIALLY_VALIDATED (manual/synthetic). Library equivalence BLOCKED.

## Evidence
- Phase 24/25 code uses G(T_i-) for event weights, G(h) for beyond-horizon (reviewed).
- Synthetic manual-reference tests pass (random censoring, tied event/censoring, no-censoring=plain Brier).
- scikit-survival not installed; no env-changing install. No sksurv `brier_score` comparison.

## Remaining
- sksurv comparison when approved/available.