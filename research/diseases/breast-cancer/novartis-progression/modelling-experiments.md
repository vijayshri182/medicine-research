# Modelling Experiments

## Baseline (Phase 3)
- Cox PH on baseline tabular features (lifelines), 5-fold patient-level CV.
- Fallback: HistGradientBoostingRegressor on time proxy if lifelines unavailable.

## Advanced (Phase 5/7)
- HistGradientBoostingRegressor, XGBoost, LightGBM, Cox PH on engineered features.
- CV metric: Harrell's C-index (patient-level GroupKFold).
- Ensemble: rank-average of available models.

## Results
To be populated after Kaggle execution. Do not fabricate scores. Record mean ± std per model and ensemble, plus ablation (baseline vs engineered).