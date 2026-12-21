# Phase 24 — Reference Implementation Comparison

## Environment
- Python 3.14.3, numpy 2.5.5, pandas 2.3.3, scipy 1.18.1, scikit-learn 1.10.0, lifelines 0.30.3.
- `scikit-survival` (sksurv): **not installed**.

## Comparison performed
Because sksurv is unavailable (no package install/change performed), comparison was against an **independent manual reference implementation** in tests (`tests/test_phase24_ipcw_validation.py`) using the same Graf-style formula computed by explicit loop.

### Executed synthetic cases
| Case | Result |
|---|---|
| Random censoring (train fit separate) | PASS (abs diff < 1e-10) |
| Tied event/censoring at same time (G(t-) vs G(t) matters) | PASS (abs diff < 1e-10) |
| No censoring reduces to plain Brier | PASS (abs diff < 1e-8) |
| KM left-limit at event time (no censoring) | PASS |

## Blocker
- Direct comparison to `sksurv.metrics.brier_score` **BLOCKED** (package not installed; no environment-altering install performed).

## Interpretation
Implementation is mathematically validated against independent formula and synthetic edge cases. It is **not** library-equivalence-validated against scikit-survival.