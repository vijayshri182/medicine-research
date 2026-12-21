# Phase 24 — Fold-Specific Censoring-Aware Evaluation

## Executed
Script: `scripts/run_phase24_fold_evaluation.py` (local, real data).  
Model: **Phase 19.4 frozen CoxPH reference** (140 features, penalizer=2.0, l1_ratio=0.0, GroupKFold by USUBJID, 5 folds, seed 42).  
No model changes. No Kaggle submission.

## Method
- Fold-contained preprocessing (`prepare_fold`).
- Censoring KM fit on training fold only (`ipcw_brier_score`).
- Survival probabilities from `CoxPHFitter.predict_survival_function()` (uses fitted baseline survival; no parameter change).
- Metrics: Harrell C-index (risk ranking) and IPCW Brier (absolute survival probability error) reported separately.

## Results (from artifacts/local/phase24/phase24_fold_eval.json)
| Horizon | Mean IPCW Brier | Std | All folds supported |
|---:|---:|---:|---:|
| 365 days | 0.146825 | 0.019077 | true |
| 730 days | 0.228467 | 0.008600 | true |

All 5 folds supported at both horizons (support checks passed; see JSON for per-fold counts/weights).

## Interpretation
- The frozen CoxPH **can produce survival probabilities** via fitted baseline survival function; this was executed.
- Brier scores are reported as research evidence only; no clinical calibration claim.
- C-index remains the ranking metric; Brier measures probability accuracy under censoring assumptions.