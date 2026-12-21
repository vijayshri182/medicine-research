# Phase 21 — Independent Model Development and Validation

- Commit: `cd748e14038bf945951fa33cbec36ca158836073`
- Scope: local research only. No Kaggle submission. Phase 19.4 frozen baseline unchanged.

## 1. Read-only Kaggle submission status
- Competition: `novartis-breastcancer`
- Submission ref: `60213026` (kernel `indiancouple/novartis-bc-final` v6, file `submission.csv`)
- Submitted: `2026-12-21 09:55:00.343000`
- Status: `SubmissionStatus.COMPLETE`
- Public score: `0.64`
- Private score: `None`
- Pending: `False`

## 2. Dependency / feasibility
- python: 3.13.17
- lifelines: True
- sklearn: True
- sksurv: False
- xgboost: False
- catboost: False
- lightgbm: False

## 3. Validation design (identical for executed candidates)
- Split: GroupKFold by USUBJID, n_splits=5, seed=42
- Metric: Harrell C-index (type-2-only; train contains STUDYTYPE=2 only)
- Leakage control: fold-contained category maps and median imputation via prepare_fold()
- Leakage control: no test labels used
- Leakage control: no leaderboard feedback used for selection/tuning
- Leakage control: patient-level GroupKFold by USUBJID
- Type 1 supervised validation: False (No labeled Type 1 rows in train.csv; test has 3 unlabeled Type 1 rows only.)

## 4. Executed candidates (real local runs)

| Candidate | Family | Representation | Params | Features | CV mean C | CV std | Delta vs frozen |
|---|---|---|---:|---:|---:|---:|---:|
| cox_all_engineered_287_audit_representation | cox_ph | all_engineered_audit_287 | `{"l1_ratio": 0.0, "penalizer": 2.0}` | 414 | 0.588928 | 0.016062 | +0.011673 |
| cox_frozen_phase19_4_reference | cox_ph | frozen_pruned_140 | `{"l1_ratio": 0.0, "penalizer": 2.0}` | 140 | 0.577255 | 0.024290 | +0.000000 |
| cox_primary_276_representation | cox_ph | primary_276 | `{"l1_ratio": 0.0, "penalizer": 2.0}` | 403 | 0.564376 | 0.013834 | -0.012879 |
| cox_lasso_l1_1_0 | cox_ph | frozen_pruned_140 | `{"l1_ratio": 1.0, "penalizer": 2.0}` | 140 | 0.546117 | 0.028934 | -0.031138 |
| cox_elastic_net_l1_0_5 | cox_ph | frozen_pruned_140 | `{"l1_ratio": 0.5, "penalizer": 2.0}` | 140 | 0.546103 | 0.028934 | -0.031152 |

## 5. Fold-level results
### cox_all_engineered_287_audit_representation
- Folds: [0.5796429992609857, 0.5907485653023901, 0.5778783592644979, 0.576889848812095, 0.6194808204890485]
- Fold details: [{"fold": 1, "n_train": 916, "n_valid": 230, "c_index_type2": 0.5796429992609857, "events_valid": 125, "censored_valid": 105}, {"fold": 2, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5907485653023901, "events_valid": 117, "censored_valid": 112}, {"fold": 3, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5778783592644979, "events_valid": 128, "censored_valid": 101}, {"fold": 4, "n_train": 917, "n_valid": 229, "c_index_type2": 0.576889848812095, "events_valid": 112, "censored_valid": 117}, {"fold": 5, "n_train": 917, "n_valid": 229, "c_index_type2": 0.6194808204890485, "events_valid": 124, "censored_valid": 105}]

### cox_frozen_phase19_4_reference
- Folds: [0.5647490193849127, 0.6108028000252255, 0.5622065063649222, 0.54757790805307, 0.6009386950979256]
- Fold details: [{"fold": 1, "n_train": 916, "n_valid": 230, "c_index_type2": 0.5647490193849127, "events_valid": 125, "censored_valid": 105}, {"fold": 2, "n_train": 917, "n_valid": 229, "c_index_type2": 0.6108028000252255, "events_valid": 117, "censored_valid": 112}, {"fold": 3, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5622065063649222, "events_valid": 128, "censored_valid": 101}, {"fold": 4, "n_train": 917, "n_valid": 229, "c_index_type2": 0.54757790805307, "events_valid": 112, "censored_valid": 117}, {"fold": 5, "n_train": 917, "n_valid": 229, "c_index_type2": 0.6009386950979256, "events_valid": 124, "censored_valid": 105}]

### cox_primary_276_representation
- Folds: [0.5646353248820419, 0.5781358390616131, 0.5604526166902405, 0.5406047516198704, 0.5780507590682582]
- Fold details: [{"fold": 1, "n_train": 916, "n_valid": 230, "c_index_type2": 0.5646353248820419, "events_valid": 125, "censored_valid": 105}, {"fold": 2, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5781358390616131, "events_valid": 117, "censored_valid": 112}, {"fold": 3, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5604526166902405, "events_valid": 128, "censored_valid": 101}, {"fold": 4, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5406047516198704, "events_valid": 112, "censored_valid": 117}, {"fold": 5, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5780507590682582, "events_valid": 124, "censored_valid": 105}]

### cox_lasso_l1_1_0
- Folds: [0.5294468762435336, 0.5869016837989531, 0.5444978783592646, 0.5033323048441839, 0.5664039865569591]
- Fold details: [{"fold": 1, "n_train": 916, "n_valid": 230, "c_index_type2": 0.5294468762435336, "events_valid": 125, "censored_valid": 105}, {"fold": 2, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5869016837989531, "events_valid": 117, "censored_valid": 112}, {"fold": 3, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5444978783592646, "events_valid": 128, "censored_valid": 101}, {"fold": 4, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5033323048441839, "events_valid": 112, "censored_valid": 117}, {"fold": 5, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5664039865569591, "events_valid": 124, "censored_valid": 105}]

### cox_elastic_net_l1_0_5
- Folds: [0.5294468762435336, 0.5868386201677492, 0.5445544554455446, 0.5032705954952176, 0.5664039865569591]
- Fold details: [{"fold": 1, "n_train": 916, "n_valid": 230, "c_index_type2": 0.5294468762435336, "events_valid": 125, "censored_valid": 105}, {"fold": 2, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5868386201677492, "events_valid": 117, "censored_valid": 112}, {"fold": 3, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5445544554455446, "events_valid": 128, "censored_valid": 101}, {"fold": 4, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5032705954952176, "events_valid": 112, "censored_valid": 117}, {"fold": 5, "n_train": 917, "n_valid": 229, "c_index_type2": 0.5664039865569591, "events_valid": 124, "censored_valid": 105}]

## 6. Blocked / not executed
- rsf_sksurv (random_survival_forest): scikit-survival not installed in local environment (missing: ['scikit-survival'])
- gbsa_sksurv (gradient_boosted_survival): scikit-survival not installed in local environment (missing: ['scikit-survival'])
- xgboost_cox_survival (gradient_boosted_survival): xgboost not installed in local environment (missing: ['xgboost'])

## 7. Calibration / subgroup (descriptive OOF)
### cox_all_engineered_287_audit_representation
- Calibration quintiles: [{"bucket": "(0.38, 0.82]", "n": 230, "mean_pred_risk": 0.7290875195675695, "event_rate": 0.40869565217391307, "mean_progressday": 1165.7434782608696}, {"bucket": "(0.82, 0.931]", "n": 229, "mean_pred_risk": 0.8794244909024816, "event_rate": 0.4847161572052402, "mean_progressday": 957.5152838427948}, {"bucket": "(0.931, 1.043]", "n": 229, "mean_pred_risk": 0.9847004436105526, "event_rate": 0.5240174672489083, "mean_progressday": 937.5807860262008}, {"bucket": "(1.043, 1.206]", "n": 229, "mean_pred_risk": 1.1163312476049811, "event_rate": 0.5676855895196506, "mean_progressday": 808.8908296943231}, {"bucket": "(1.206, 3.841]", "n": 229, "mean_pred_risk": 1.47592646570523, "event_rate": 0.6593886462882096, "mean_progressday": 739.5938864628821}]
- Subgroup OOF C-index: {"MENOSTAT": [{"group": "1.0", "n": 119, "events": 68, "c_index": 0.5126655152561889}, {"group": "2.0", "n": 1016, "events": 532, "c_index": 0.6030402777311706}], "AGEGROUP": [{"group": "1", "n": 107, "events": 60, "c_index": 0.5222555638909727}, {"group": "2", "n": 257, "events": 159, "c_index": 0.5801794052592775}, {"group": "3", "n": 343, "events": 189, "c_index": 0.5727463571252162}, {"group": "4", "n": 315, "events": 151, "c_index": 0.6248399709352618}, {"group": "5", "n": 124, "events": 47, "c_index": 0.6036603660366037}], "META": [{"group": "1.0", "n": 1116, "events": 603, "c_index": 0.5821592462409686}]}

### cox_frozen_phase19_4_reference
- Calibration quintiles: [{"bucket": "(0.523, 0.88]", "n": 230, "mean_pred_risk": 0.8047003755215736, "event_rate": 0.43478260869565216, "mean_progressday": 1128.8217391304347}, {"bucket": "(0.88, 0.959]", "n": 229, "mean_pred_risk": 0.9201180804524082, "event_rate": 0.5065502183406113, "mean_progressday": 967.7467248908297}, {"bucket": "(0.959, 1.037]", "n": 229, "mean_pred_risk": 0.9951378254824187, "event_rate": 0.4890829694323144, "mean_progressday": 898.707423580786}, {"bucket": "(1.037, 1.147]", "n": 229, "mean_pred_risk": 1.0891432415559867, "event_rate": 0.5764192139737991, "mean_progressday": 824.7510917030568}, {"bucket": "(1.147, 1.706]", "n": 229, "mean_pred_risk": 1.2538401245600237, "event_rate": 0.6375545851528385, "mean_progressday": 789.4585152838428}]
- Subgroup OOF C-index: {"MENOSTAT": [{"group": "1.0", "n": 119, "events": 68, "c_index": 0.4923239301477643}, {"group": "2.0", "n": 1016, "events": 532, "c_index": 0.5875033175818108}], "AGEGROUP": [{"group": "1", "n": 107, "events": 60, "c_index": 0.48699674918729685}, {"group": "2", "n": 257, "events": 159, "c_index": 0.5517940525927746}, {"group": "3", "n": 343, "events": 189, "c_index": 0.5707705606322548}, {"group": "4", "n": 315, "events": 151, "c_index": 0.5974360748763019}, {"group": "5", "n": 124, "events": 47, "c_index": 0.5961596159615962}], "META": [{"group": "1.0", "n": 1116, "events": 603, "c_index": 0.5697739699277485}]}

### cox_primary_276_representation
- Calibration quintiles: [{"bucket": "(0.454, 0.84]", "n": 230, "mean_pred_risk": 0.7505742668055059, "event_rate": 0.45217391304347826, "mean_progressday": 1143.7304347826087}, {"bucket": "(0.84, 0.935]", "n": 229, "mean_pred_risk": 0.8908250415599632, "event_rate": 0.5240174672489083, "mean_progressday": 916.4454148471616}, {"bucket": "(0.935, 1.036]", "n": 229, "mean_pred_risk": 0.9826174670680553, "event_rate": 0.5021834061135371, "mean_progressday": 912.8165938864629}, {"bucket": "(1.036, 1.183]", "n": 229, "mean_pred_risk": 1.0996221353868165, "event_rate": 0.5633187772925764, "mean_progressday": 858.5414847161572}, {"bucket": "(1.183, 3.936]", "n": 229, "mean_pred_risk": 1.4309539462299408, "event_rate": 0.6026200873362445, "mean_progressday": 777.8864628820961}]
- Subgroup OOF C-index: {"MENOSTAT": [{"group": "1.0", "n": 119, "events": 68, "c_index": 0.48061792362310496}, {"group": "2.0", "n": 1016, "events": 532, "c_index": 0.5787540535511091}], "AGEGROUP": [{"group": "1", "n": 107, "events": 60, "c_index": 0.4904976244061015}, {"group": "2", "n": 257, "events": 159, "c_index": 0.5502785287130335}, {"group": "3", "n": 343, "events": 189, "c_index": 0.550024697456162}, {"group": "4", "n": 315, "events": 151, "c_index": 0.6011383689145704}, {"group": "5", "n": 124, "events": 47, "c_index": 0.5553555355535553}], "META": [{"group": "1.0", "n": 1116, "events": 603, "c_index": 0.5588337238820543}]}

### cox_lasso_l1_1_0
- Calibration quintiles: [{"bucket": "(0.9999968, 0.9999993]", "n": 230, "mean_pred_risk": 0.9999987093627725, "event_rate": 0.4782608695652174, "mean_progressday": 1040.0260869565218}, {"bucket": "(0.9999993, 0.9999997]", "n": 229, "mean_pred_risk": 0.9999995146388279, "event_rate": 0.5545851528384279, "mean_progressday": 947.8471615720524}, {"bucket": "(0.9999997, 1.0000002]", "n": 229, "mean_pred_risk": 0.9999999638240044, "event_rate": 0.4890829694323144, "mean_progressday": 936.8078602620087}, {"bucket": "(1.0000002, 1.0000008]", "n": 229, "mean_pred_risk": 1.000000498117808, "event_rate": 0.5633187772925764, "mean_progressday": 852.7292576419214}, {"bucket": "(1.0000008, 1.0000029]", "n": 229, "mean_pred_risk": 1.000001270599393, "event_rate": 0.5589519650655022, "mean_progressday": 832.4628820960698}]
- Subgroup OOF C-index: {"MENOSTAT": [{"group": "1.0", "n": 119, "events": 68, "c_index": 0.5015352139704471}, {"group": "2.0", "n": 1016, "events": 532, "c_index": 0.5514293820298415}], "AGEGROUP": [{"group": "1", "n": 107, "events": 60, "c_index": 0.48874718679669915}, {"group": "2", "n": 257, "events": 159, "c_index": 0.5481895633652822}, {"group": "3", "n": 343, "events": 189, "c_index": 0.5456779451716474}, {"group": "4", "n": 315, "events": 151, "c_index": 0.5544271824504342}, {"group": "5", "n": 124, "events": 47, "c_index": 0.5592559255925592}], "META": [{"group": "1.0", "n": 1116, "events": 603, "c_index": 0.539049990236282}]}

### cox_elastic_net_l1_0_5
- Calibration quintiles: [{"bucket": "(0.9999971000000001, 0.9999993]", "n": 230, "mean_pred_risk": 0.9999987729669623, "event_rate": 0.46956521739130436, "mean_progressday": 1055.4434782608696}, {"bucket": "(0.9999993, 0.9999998]", "n": 229, "mean_pred_risk": 0.9999995347771137, "event_rate": 0.5676855895196506, "mean_progressday": 925.528384279476}, {"bucket": "(0.9999998, 1.0000002]", "n": 229, "mean_pred_risk": 0.9999999676942177, "event_rate": 0.49344978165938863, "mean_progressday": 934.82096069869}, {"bucket": "(1.0000002, 1.0000008]", "n": 229, "mean_pred_risk": 1.0000004844037023, "event_rate": 0.5327510917030568, "mean_progressday": 860.4541484716157}, {"bucket": "(1.0000008, 1.0000028]", "n": 229, "mean_pred_risk": 1.000001201400818, "event_rate": 0.5807860262008734, "mean_progressday": 833.5589519650655}]
- Subgroup OOF C-index: {"MENOSTAT": [{"group": "1.0", "n": 119, "events": 68, "c_index": 0.4971214738054116}, {"group": "2.0", "n": 1016, "events": 532, "c_index": 0.5523293237624276}], "AGEGROUP": [{"group": "1", "n": 107, "events": 60, "c_index": 0.48349587396849214}, {"group": "2", "n": 257, "events": 159, "c_index": 0.5475342016875563}, {"group": "3", "n": 343, "events": 189, "c_index": 0.5465670535934799}, {"group": "4", "n": 315, "events": 151, "c_index": 0.55525760354313}, {"group": "5", "n": 124, "events": 47, "c_index": 0.5586558655865587}], "META": [{"group": "1.0", "n": 1116, "events": 603, "c_index": 0.539379515719586}]}

## 8. Decision
- Selected for next step: `cox_frozen_phase19_4_reference`
- Reason: Frozen Phase 19.4 reference retained. No eligible executed candidate showed a stable, meaningful improvement over the frozen reference under identical patient-level CV. Elastic net/lasso and primary-276 representation performed worse than frozen. The all-engineered 287 audit representation had higher mean CV but is audit-only (includes Phase 10-excluded provenance/missingness-risk features) and is not eligible for promotion. RSF/GBSA blocked by missing dependencies; no blend performed.
- Blend performed: False (No individually superior eligible validated components; blending would add complexity without evidenced gain and would risk selection bias.)

## 9. Limitations
- Type 2 only labeled data (n=1146); no external cohort.
- Small fold variance and limited sample size; CV differences are small.
- RSF/GBSA not executed due missing local dependencies.
- Calibration is descriptive (risk quintiles vs observed event rate), not full IPCW Brier analysis.
- All-engineered 287 representation is audit-only (contains Phase 10-excluded features) and not eligible for promotion.
- No Kaggle submission made.

## 10. Boundaries
- No Kaggle submission made. No Phase 19.4 baseline changes. No patient-level data in git.
