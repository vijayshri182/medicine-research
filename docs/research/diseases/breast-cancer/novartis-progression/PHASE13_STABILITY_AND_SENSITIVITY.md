# Phase 13 — Coefficient Stability and Penalizer Sensitivity

**Date:** 2026-12-21 (local)  
**Execution:** local only. No Kaggle. No submission. No new algorithms.

## Objective
Before adopting the Phase 12 all-engineered candidate, test whether its modest CV gain is stable across penalizer settings and whether Cox coefficients are directionally consistent across folds.

## Methods
- Primary baseline (276 features) vs primary + all Day-99 engineered features (403 input features); proxies excluded in both.
- Identical GroupKFold by USUBJID, n_splits=5, seed=42. CoxPHFitter penalizer ∈ {1,2,5,10}, l1_ratio=0.0.
- Fold-contained preprocessing. Metric: Harrell C-index, **type-2-only**. n=1146, events=606, censored=540.

## Results (real, local)
### Penalizer sensitivity
| Penalizer | Primary mean (std) | All-engineered mean (std) | All - Primary |
|---:|---:|---:|---:|
| 1 | 0.5528 (0.0164) | 0.5678 (0.0108) | +0.0150 |
| 2 | 0.5479 (0.0178) | 0.5644 (0.0138) | +0.0165 |
| 5 | 0.5455 (0.0204) | 0.5600 (0.0169) | +0.0145 |
| 10 | 0.5441 (0.0212) | 0.5563 (0.0184) | +0.0123 |

All-engineered is better than primary at every tested penalizer; the increment is modest (0.012–0.017) but directionally consistent.

### Coefficient stability (penalizer=2)
- Primary: 122/ (post-filter) features have 100% sign consistency across folds; all-engineered: 210 features.
- Largest absolute mean coefficients are dominated by sparse AE/CTC/MH category flags (e.g., `CTCHLG_17`, `SAEHLG_19`, `MHHLG_36`) with sign consistency 1.0 in several folds. These are association/stability signals only, not causal and not proof of clinical timing validity.

Machine-readable record: `artifacts/local/phase13/stability_results.json` (gitignored).

## Interpretation (honest)
- The all-engineered candidate's CV advantage over the primary baseline is **stable across penalizer strength** and not a single-configuration artifact.
- However, the gain remains small relative to fold std; no external validation, no type-1 validation.
- Dominant coefficients from sparse adverse-event/medical-history category flags highlight provenance/timing caution (Phase 10 flagged H/CM/SAE/CTC category timing uncertainty). Stability of an association does not equal clinical validity.
- Adoption decision: keep primary baseline unchanged for now; all-engineered candidate is a reproducible challenger requiring provenance-aware feature review before promotion.

## Next
Provenance-aware feature pruning: test all-engineered minus unverified/sparse AE/CTC/MH/SAE/CM category blocks vs primary baseline on identical folds. If gain persists without those blocks, promote challenger. No Kaggle/submission.
