# Phase 26 — Robustness Analysis

## Leave-one-fold-out (delta = CoxPH-KM)
### 365d
All leave-one-fold-out means remain negative (Cox better): [-0.00189, -0.00102, -0.00155, -0.00170, -0.00175] (remaining 4/4 better in all cases).

### 730d
All leave-one-fold-out means remain negative: [-0.00477, -0.00358, -0.00499, -0.00624, -0.00392] (remaining 3/4 or 4/4 better).

## Interpretation
- Direction of effect is stable to leaving out any single fold.
- Does not substitute for external validation or refit bootstrap.

## Not run
- Alternative censoring-boundary convention sensitivity (would change estimand; only documented).
- Large grid of evaluation settings (avoided by design).