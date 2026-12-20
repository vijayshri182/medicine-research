# Survival Analysis (Phase 3)

## Status
Baseline survival analysis to be run in Kaggle runtime (internet disabled). This document records methodology and results.

## Method
- Outcome: `PROGRESS` (event), `PROGRESSDAY` (time).
- Training cohort: 1,146 patients, all `STUDYTYPE = 2`; 606 events (52.9%), 540 censored.
- Event times range 100–2,035 days; censoring 100–2,515 days.
- All features restricted to Day 99.

## Planned analyses
1. Kaplan–Meier overall and by key strata (stage, metastasis, therapy flags) on training.
2. Cox PH baseline model using tabular baseline features.
3. Patient-level cross-validation (group by USUBJID) with Harrell's C-index.
4. Domain-stratified C-index not applicable to training (single stratum); distribution analysis for type 1 in `domain-shift.md`.
5. Longitudinal value-add ablation (Phase 4).

## Results
To be populated after Kaggle run. Record C-index mean ± std across folds, overfitting checks, feature importance.

## Limitations
- Training only STUDYTYPE 2; no labelled type 1 performance.
- Visible test has 6 placeholder rows; real cohort ~920.