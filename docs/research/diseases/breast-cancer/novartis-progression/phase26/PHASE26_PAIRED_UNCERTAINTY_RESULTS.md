# Phase 26 — Paired Uncertainty Results

## OOF paired patient bootstrap (500 replicates, seed=42)

| Horizon | Point delta | Boot mean | Boot std | 95% CI | P(delta<0) | Success/Failed |
|---:|---:|---:|---:|---:|---:|---:|
| 365d | -0.001582 | -0.001587 | 0.000574 | [-0.002738, -0.000483] | 0.996 | 500/0 |
| 730d | -0.004699 | -0.004759 | 0.001377 | [-0.007457, -0.002233] | 1.000 | 500/0 |

## Interpretation (cautious)
- Under the **conditional fixed-prediction OOF bootstrap**, the delta is consistently negative (favors CoxPH) and the percentile CI excludes zero at both horizons.
- This **does not** establish full-procedure statistical significance because model refit variability is not included.
- Effect sizes remain small in absolute Brier terms (0.0016–0.0047).
- 5 folds are not independent studies.

## Status
PARTIALLY_VALIDATED (conditional uncertainty). Full-pipeline bootstrap PROPOSED.