# Phase 20 — Data Certification & Cohort Validation Readiness

- Commit: `d9da621a62b2c04f7bd05fbfaa1367760691b251`
- Data root: `C:\Vijay_GitHub\medicine-research\novartis-breastcancer`
- Scope: certification only. No Kaggle submission. Phase 19.4 frozen baseline unchanged.

## 1. Cohort definition / sizes
- Train STUDYTYPE counts: {'2': 1146}
- Test STUDYTYPE counts: {'1': 3, '2': 3}
- STUDYTYPE 2: n=1146, events=606, censored=540, event_rate=0.528796, PROGRESSDAY min/max/median=100.0/2515.0/772.5

## 2. Endpoint / censoring
- Event: `PROGRESS` (1=progression event, 0=censored/non-event at PROGRESSDAY)
- Time: `PROGRESSDAY` days, range 100.0–2515.0
- Censoring assumption: observed as PROGRESS==0 with observed PROGRESSDAY; no independent clinical adjudication beyond provided labels.

## 3. Missingness / data quality
- Train all-blank columns: 0
- Test all-blank columns: 0
- Key-column missingness (train):
  - USUBJID: missing=0 (0.0%)
  - STUDYTYPE: missing=0 (0.0%)
  - PROGRESS: missing=0 (0.0%)
  - PROGRESSDAY: missing=0 (0.0%)
  - ETHNIC: missing=0 (0.0%)
  - MENOSTAT: missing=11 (0.96%)
  - AGEGROUP: missing=0 (0.0%)
  - STAGEINIT: missing=54 (4.712%)
  - STAGEBSL: missing=10 (0.873%)
  - LOC: missing=4 (0.349%)
  - THERAPY1: missing=0 (0.0%)

## 4. ID / split / leakage integrity
- Train n=1146 unique=True blank=0
- Test n=6 unique=True blank=0
- Train/test overlap count=0 (patient-level split OK=True)
- Forbidden targets present in raw train features: []
- Unverified post-baseline candidates present in raw train features: ['AEACNRIB', 'CMCOUNT', 'CTCCOUNT', 'MHCOUNT', 'SAECOUNT']
- Built frozen feature count: 140
- Built forbidden/excluded/pruned remaining: [] / [] / []

## 5. Referential integrity (train longitudinal)
- ECG: rows=2324, patients=930, ids_not_in_train_baseline=0, blank_ids=0
- ECOG: rows=4311, patients=1041, ids_not_in_train_baseline=0, blank_ids=0
- PriorMED: rows=1180, patients=622, ids_not_in_train_baseline=0, blank_ids=0
- PriorRAD: rows=738, patients=600, ids_not_in_train_baseline=0, blank_ids=0
- PriorSUR: rows=909, patients=725, ids_not_in_train_baseline=0, blank_ids=0
- QS1: rows=1336, patients=889, ids_not_in_train_baseline=0, blank_ids=0
- QS2: rows=1335, patients=887, ids_not_in_train_baseline=0, blank_ids=0
- VS: rows=4632, patients=1120, ids_not_in_train_baseline=0, blank_ids=0

## 6. Type 1 feasibility
- Labeled Type 1 rows in train: 0
- Labeled Type 2 rows in train: 1146
- Can fit Type 1 survival model: False
- Can validate Type 1 discrimination: False
- Reason: No labeled Type 1 rows in train.csv; only 3 Type 1 rows exist in unlabeled test.csv. Type 1 survival modelling/validation is not feasible with available labeled data.

## 7. Type 2 baseline reproducibility (frozen Phase 18/19.4 candidate)
- Model: cox_ph (penalizer=2.0, l1_ratio=0.0, n_splits=5, seed=42)
- Features: 140 (frozen_feature_match=True)
- CV mean/std: 0.5772549857852112 / 0.02428974597759089
- Fold scores: [0.5647490193849127, 0.6108028000252255, 0.5622065063649222, 0.54757790805307, 0.6009386950979256]
- Matches Phase 18 frozen CV exactly: True

## 8. Conclusions / blockers
- Type 2 cohort is certifiable for continued internal CV research under existing caveats (single-cohort labeled domain, GroupKFold by USUBJID).
- Type 1 is **not** certifiable for supervised survival validation with available labeled data (0 labeled Type 1 train rows; 3 unlabeled test rows).
- No leakage signals found in forbidden target columns or frozen built feature set; unverified post-baseline count columns remain excluded by policy.
- Phase 19.4 baseline remains frozen. Next research should target Type-2-only robustness/calibration/model alternatives after this certification, not Type 1 claims.
