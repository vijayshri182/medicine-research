# Phase 25 — Fold Comparison (CoxPH vs Training-Fold KM)

## Setup
- Model: frozen Phase 19.4 CoxPH (140 features, penalizer=2.0, l1_ratio=0.0)
- Baseline: training-fold Kaplan-Meier constant survival prediction per horizon
- Folds: GroupKFold by USUBJID, 5 folds, seed 42
- Metric: IPCW Brier (train-fold censoring KM). Delta = CoxPH_Brier - KM_Brier (negative = CoxPH better)

## Aggregate (from artifacts/local/phase25/phase25_results.json)
| Horizon | CoxPH Brier mean±std | KM Brier mean±std | Delta mean±std | Cox better folds | Supported |
|---:|---:|---:|---:|---:|---:|
| 365d | 0.146825 ± 0.019077 | 0.148408 ± 0.019476 | -0.001582 ± 0.001002 | 5/5 | Yes |
| 730d | 0.228467 ± 0.008600 | 0.233166 ± 0.008778 | -0.004699 ± 0.003715 | 4/5 | Yes |

## Interpretation
- CoxPH shows small lower Brier error than KM baseline at both horizons.
- Differences are small (0.0016–0.0047 absolute Brier). Not claimed as statistically significant or clinically meaningful.
- 365d consistent across all 5 folds; 730d better in 4/5 folds.
- Both models use same held-out patients and same training-fold censoring estimator.