# Ensemble and Submission

## Ensemble strategy
Rank-average of available model predictions (HGB, XGBoost, LightGBM, Cox). Ensemble only if it improves robust CV C-index; otherwise select best single model.

## Submission generation
- Notebook: `notebooks/kaggle_final.ipynb`.
- Discovers data root dynamically; no hardcoded counts/IDs.
- Produces `submission.csv` with exactly `USUBJID,prediction`, one row per test patient, finite values.
- Validate with `src/novartis_bc/submission/validator.py` (ID order, uniqueness, finiteness).

## Kaggle constraints
- Internet disabled; self-contained notebook.
- CPU/GPU 9-hour limit; models moderate size.
- No submission to Kaggle or external commitment without explicit user approval.