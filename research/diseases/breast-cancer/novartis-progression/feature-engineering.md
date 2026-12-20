# Feature Engineering

## Day-99 restriction
All features use only observations with day ≤ 99. Implemented in `src/novartis_bc/features/aggregation.py` and `engineering.py`. Prior history included only if start/surgery day ≤ 99; ongoing treatments flagged.

## Engineered feature groups
- VS: count, mean/min/max/last of HR, BP, weight, height.
- ECOG: trajectory summary.
- ECG: aggregates + missingness indicators + out-of-range flags (plausible ranges in `ECG_PLAUSIBLE_RANGES`).
- QS1/QS2: score aggregates.
- PriorMED: count, ongoing count, unique drug count.
- PriorRAD: count, unique locations.
- PriorSUR: count, residual disease count.

## Missingness
Missing aggregated features filled with 0 after creating indicators where applicable (ECG). Baseline missingness taxonomy in dataset-dictionary.md; baseline imputation in notebook is provisional and flagged by reviewer.

## Alignment
Train/test feature key parity enforced by `build_patient_features` (targets excluded). Verified by `test_engineering.py`.

## Unverified columns
`SAECOUNT`, `CTCCOUNT`, `AEACNRIB`, `MHCOUNT`, `CMCOUNT` flagged as potentially post-baseline; excluded from baseline notebook pending provenance verification.