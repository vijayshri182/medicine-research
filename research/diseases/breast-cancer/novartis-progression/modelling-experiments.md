# Modelling Experiments

## Baseline (Phase 3)
- Cox PH on baseline tabular features (lifelines), 5-fold patient-level CV.
- Fallback: HistGradientBoostingRegressor on time proxy if lifelines unavailable.

## Advanced (Phase 5/7)
- Primary (validated survival): Cox PH (lifelines), Random Survival Forest and Gradient Boosting Survival Analysis (scikit-survival if available).
- Risk direction: all validated models use higher prediction = higher progression risk. scikit-survival `predict()` returns risk score directly (no negation). Cox uses `predict_partial_hazard`. Experimental regression surrogates negate their time-proxy prediction to align direction.
- Experimental (censoring-unaware) baselines: HistGradientBoostingRegressor, XGBoost, LightGBM on time proxy. Reported separately, not as validated survival models.
- Preprocessing: imputers/encoders fit inside each CV fold; consistent train/test category mapping; unseen categories → -1.
- CV metric: Harrell's C-index (patient-level GroupKFold); domain-stratified = 0.5*C1+0.5*C2.
- Ensemble: rank-average of validated survival models only; retained only if improves robust CV.

## Results
To be populated after Kaggle execution. Do not fabricate scores. Record mean ± std per model and ensemble, plus ablation (baseline vs engineered).