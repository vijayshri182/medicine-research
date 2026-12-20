# Phase 14 — Provenance-Aware Feature Pruning

**Date:** 2026-12-21 (local)  
**Execution:** local only. No Kaggle. No submission. No new algorithms.

## Objective
Test whether the all-engineered challenger's CV gain persists after removing sparse AE/CTC/MH/CM category blocks that dominate coefficients but have timing/provenance uncertainty (Phases 10/13).

## Methods
- Primary baseline (276), all-engineered (403), all-engineered minus prefixes `SAEHLG_, SAESOC_, CTCHLG_, CTCSOC_, MHHLG_, MHSOC_, CMATC_` (140 features).
- Proxies and unverified columns excluded in all sets (guard asserted).
- Identical GroupKFold by USUBJID, n_splits=5, seed=42. CoxPHFitter(penalizer=2.0,l1_ratio=0.0). Harrell C-index, **type-2-only**.

## Results (real, local)
| Experiment | n | CV mean | CV std | Fold scores | Mean diff vs primary |
|---|---:|---:|---:|---|---:|
| Primary baseline | 276 | 0.547869 | 0.017770 | [0.564237,0.574037,0.533805,0.530238,0.537026] | 0.000000 |
| All engineered | 403 | 0.564376 | 0.013834 | [0.572417,0.585297,0.549739,0.551318,0.563109] | +0.016507 |
| All engineered, pruned AE/CTC/MH/CM | 140 | 0.577255 | 0.024290 | [0.564749,0.610803,0.562207,0.547578,0.600939] | +0.029386 |

Machine-readable record: `artifacts/local/phase14/pruning_results.json` (gitignored).

## Interpretation (honest)
- Removing the sparse/uncertain category blocks **improves** mean CV over both primary and all-engineered: 0.5773 vs 0.5479/0.5644.
- However, std increases (0.0243) and n=5 folds; the +0.0294 gain over primary is near fold variability. This is a promising challenger, not definitive validation.
- The result supports the hypothesis that some sparse category flags added noise/provenance risk rather than stable clinical signal.
- Still type-2-only; no type-1/external validation; no causal claims.

## Next
Validate pruned challenger with penalizer sensitivity and paired stability; if stable and reproducible, promote as best reproducible type-2-only challenger while keeping primary baseline unchanged until reviewed. No Kaggle/submission.
