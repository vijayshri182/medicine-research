# Phase 21 Protocol

- Objective: independently evaluate survival-model candidates against frozen Phase 19.4 under identical patient-level CV.
- Frozen reference: Phase 19.4 (CoxPH, penalizer=2.0, l1_ratio=0.0, 140 frozen pruned features, GroupKFold by USUBJID, n_splits=5, seed=42).
- Data: local `novartis-breastcancer/` (gitignored). Labeled train is STUDYTYPE=2 only (n=1146). Test is unlabeled (n=6: 3 Type 1, 3 Type 2).
- No Kaggle submission. No leaderboard-driven tuning. No Phase 19.4 changes.

## Candidates (predeclared)
- Cox frozen reference (executed).
- Cox elastic net (l1_ratio=0.5, same penalizer/features) (executed).
- Cox lasso (l1_ratio=1.0, same penalizer/features) (executed).
- Cox on primary 276-feature representation (executed, alternative representation).
- Cox on all-engineered 287-feature audit representation (executed, audit-only representation).
- Random Survival Forest (scikit-survival) (blocked if dependency missing).
- Gradient-boosted survival (scikit-survival/xgboost) (blocked if dependency missing).

## Validation
- Identical GroupKFold splits by USUBJID, n_splits=5, seed=42.
- Fold-contained preprocessing (`prepare_fold`): category maps + median imputation fit on train fold only.
- Metric: Harrell C-index (type-2-only). Fold-level and aggregate reported.
- Calibration: descriptive OOF risk quintiles vs observed event rate.
- Subgroups: descriptive OOF C-index where group size/support allows.
- No Type 1 supervised validation claim.

## Blending rule
Only after individually validated superior components; OOF-only weight selection; no test outcomes; no leaderboard feedback; must show stable fold improvement over components.
