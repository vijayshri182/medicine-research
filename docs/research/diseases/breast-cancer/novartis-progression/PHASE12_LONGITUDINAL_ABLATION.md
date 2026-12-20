# Phase 12 — Day-99 Longitudinal / Condition Ablation vs Primary Baseline

**Date:** 2026-12-21 (local)  
**Execution:** local only. No Kaggle. No submission. No new algorithms.

## Objective
Test whether Day-99-safe longitudinal/condition features improve risk ranking over the primary validated baseline (which excludes Phase 10 proxies).

## Methods
- Primary baseline: 276 input features; proxies/unverified columns excluded by pipeline guard.
- Engineered features from `src/novartis_bc/features/` (Day-99 cutoff already applied): ECOG (7), VS (65), QS (65), ECG (48 counts).
- Combined feature set: primary baseline columns + engineered columns, still proxy-excluded.
- CV: GroupKFold by USUBJID, n_splits=5, seed=42; identical folds. CoxPHFitter(penalizer=2.0,l1_ratio=0.0), fold-contained preprocessing.
- Metric: Harrell C-index, **type-2-only**. n=1146, events=606, censored=540.

## Results (real, local)
| Experiment | n features | CV mean | CV std | Fold scores | Mean diff vs primary |
|---|---:|---:|---:|---|---:|
| Primary baseline | 276 | 0.547869 | 0.017770 | [0.564237,0.574037,0.533805,0.530238,0.537026] | 0.000000 |
| Primary + ECOG | 283 | 0.552011 | 0.016114 | [0.562194,0.572571,0.543558,0.544868,0.536868] | +0.004143 |
| Primary + ECOG + VS | 314 | 0.549783 | 0.021964 | [0.573294,0.569166,0.538752,0.519375,0.548327] | +0.001914 |
| Primary + ECOG + VS + QS | 348 | 0.554679 | 0.019472 | [0.568771,0.570195,0.548124,0.531279,0.554928] | +0.006811 |
| Primary + all engineered (incl ECG) | 403 | 0.564376 | 0.013834 | [0.572417,0.585297,0.549739,0.551318,0.563109] | +0.016507 |

Machine-readable record: `artifacts/local/phase12/longitudinal_ablation_results.json` (gitignored).

## Interpretation (honest)
- Adding Day-99 engineered features gives small positive mean differences (+0.002 to +0.017) under identical folds.
- The largest increment (all engineered, +0.0165) is near/within fold std (~0.014-0.022), with 5 folds only; not a decisive improvement.
- ECOG/VS/QS individually add little; combined engineered set is modestly better and lower variance, but this must be confirmed with stability/sensitivity analysis before adoption.
- These are associations, not causal effects. Type-1 remains unvalidated.

## Next
Assess coefficient/feature stability and sensitivity (penalizer / feature subsets) for the all-engineered candidate before considering any primary baseline change. Keep paired grouped CV and type-2-only labeling. No Kaggle/submission.
