# Phase 22 — Experiment Results

- Commit: `7492c1993d8b1fdbf4c72c2c29a1fbab45fe3004`
- No Kaggle submission. Phase 19.4 frozen baseline unchanged.
- Train rows: 1146 (STUDYTYPE={'2': 1146})

## Inventory summary (audit 414)
- Eligibility counts: {'CONDITIONAL': 115, 'AUDIT_ONLY': 299}
- Group counts: {'administrative_provenance': 1, 'baseline_clinical_demographic': 3, 'tumour_disease': 4, 'tumour_disease_or_baseline_risk_proxy': 11, 'sparse_history_category': 263, 'treatment_related': 5, 'visit_schedule': 25, 'laboratory_measurement_longitudinal': 59, 'clinical_status_longitudinal': 5, 'missingness_indicator': 6, 'treatment_history': 7, 'patient_reported_measurement_longitudinal': 25}
- Schedule-dependent: 25 | Missingness-dependent: 6 | Identifier-risk: 0 | Unknown: 0

## Results (same 5-fold GroupKFold by USUBJID, seed=42, CoxPH penalizer=2.0 l1_ratio=0.0)
| Experiment | n | mean C | std | delta vs frozen | better folds | note |
|---|---:|---:|---:|---:|---:|---|
| A_frozen_140_reference | 140 | 0.577255 | 0.024290 | +0.000000 | 0/5 | Frozen Phase 19.4 reference. |
| B_primary_403_representation | 403 | 0.564376 | 0.013834 | -0.012879 | 0/5 | Phase 10 primary representation (excludes unverified+missingness-risk proxies per code). |
| C_all_engineered_414_audit | 414 | 0.588928 | 0.016062 | +0.011673 | 4/5 | AUDIT-ONLY: includes proxy/sparse/schedule/missingness features; not promotable. |
| D_eligible_baseline_clinical | 3 | 0.551807 | 0.014248 | -0.025448 | 1/5 | Baseline clinical/demographic raw fields. |
| E_eligible_tumour_disease | 4 | 0.557838 | 0.021742 | -0.019417 | 2/5 | Tumour/disease raw fields. |
| F_eligible_treatment_history | 12 | 0.552782 | 0.017934 | -0.024473 | 0/5 | Treatment/history fields. |
| G_eligible_lab_measurement_longitudinal | 89 | 0.529548 | 0.022849 | -0.047707 | 0/5 | Lab/ECG/vitals/QS/ECOG longitudinal features (day-99 restricted). |
| H_eligible_longitudinal_no_schedule_no_missingness | 96 | 0.545797 | 0.019821 | -0.031458 | 0/5 | Longitudinal/history engineered excluding schedule/missingness indicators. |
| I_missingness_only_diagnostic | 6 | 0.508136 | 0.029736 | -0.069119 | 0/5 | DIAGNOSTIC ONLY - not promotable. |
| J_visit_schedule_only_diagnostic | 25 | 0.526010 | 0.038201 | -0.051245 | 1/5 | DIAGNOSTIC ONLY - not promotable. |
| K_admin_provenance_only_diagnostic | 1 | SKIPPED | - | - | - | too few features |
| L_clean_eligible_combined | 108 | 0.576152 | 0.023849 | -0.001103 | 2/5 | Conservative clean set excluding AUDIT_ONLY/UNKNOWN/missingness/schedule/admin/id. |
| S1_audit_minus_schedule | 389 | 0.588140 | 0.017079 | +0.010885 | 4/5 | Sensitivity: remove schedule/visit-count features. |
| S2_audit_minus_missingness | 408 | 0.587981 | 0.015026 | +0.010726 | 4/5 | Sensitivity: remove missingness indicators. |
| S3_audit_minus_schedule_missingness | 383 | 0.586495 | 0.016145 | +0.009240 | 4/5 | Sensitivity: remove schedule + missingness. |
| S4_audit_minus_schedule_missingness_proxy_sparse | 109 | 0.576152 | 0.023849 | -0.001103 | 2/5 | Sensitivity: also remove Phase 10 proxies + sparse uncertain blocks. |

## Fold details
### A_frozen_140_reference
- folds: [0.5647490193849127, 0.6108028000252255, 0.5622065063649222, 0.54757790805307, 0.6009386950979256]
- paired diff vs frozen: {'per_fold': [0.0, 0.0, 0.0, 0.0, 0.0], 'mean_diff': 0.0, 'std_diff': 0.0, 'n_folds_better': 0, 'n_folds_worse': 0}

### B_primary_403_representation
- folds: [0.5646353248820419, 0.5781358390616131, 0.5604526166902405, 0.5406047516198704, 0.5780507590682582]
- paired diff vs frozen: {'per_fold': [-0.00011369450287079808, -0.032666960963612324, -0.0017538896746817079, -0.006973156433199623, -0.022887936029667433], 'mean_diff': -0.012879127520806378, 'std_diff': 0.012754154553581122, 'n_folds_better': 0, 'n_folds_worse': 5}

### C_all_engineered_414_audit
- folds: [0.5796429992609857, 0.5907485653023901, 0.5778783592644979, 0.576889848812095, 0.6194808204890485]
- paired diff vs frozen: {'per_fold': [0.014893979876072994, -0.020054234722835407, 0.015671852899575733, 0.02931194075902499, 0.018542125391122877], 'mean_diff': 0.011673132840592237, 'std_diff': 0.016681127501961813, 'n_folds_better': 4, 'n_folds_worse': 1}

### D_eligible_baseline_clinical
- folds: [0.5744983230060826, 0.5605095541401274, 0.5486845827439887, 0.5349274915149645, 0.5404160389384634]
- paired diff vs frozen: {'per_fold': [0.00974930362116988, -0.05029324588509809, -0.013521923620933518, -0.012650416538105502, -0.060522656159462285], 'mean_diff': -0.025447787716485905, 'std_diff': 0.026047561767023296, 'n_folds_better': 1, 'n_folds_worse': 4}

### E_eligible_tumour_disease
- folds: [0.5581263145926895, 0.5649870719556032, 0.574908062234795, 0.5749151496451712, 0.5162533317881562]
- paired diff vs frozen: {'per_fold': [-0.006622704792223266, -0.04581572806962231, 0.01270155586987276, 0.027337241592101158, -0.08468536330976939], 'mean_diff': -0.01941699974192821, 'std_diff': 0.04083651998080237, 'n_folds_better': 2, 'n_folds_worse': 3}

### F_eligible_treatment_history
- folds: [0.5571883349440054, 0.5597843223812827, 0.5427157001414428, 0.525300833076211, 0.5789199211959671]
- paired diff vs frozen: {'per_fold': [-0.007560684440907295, -0.05101847764394274, -0.01949080622347943, -0.022277074976859046, -0.0220187739019585], 'mean_diff': -0.0244731634374294, 'std_diff': 0.014327291216808561, 'n_folds_better': 0, 'n_folds_worse': 5}

### G_eligible_lab_measurement_longitudinal
- folds: [0.5086407822181798, 0.5626221857854575, 0.5061386138613861, 0.5198704103671706, 0.5504693475489628]
- paired diff vs frozen: {'per_fold': [-0.056108237166732966, -0.04818061423976794, -0.056067892503536054, -0.027707497685899418, -0.05046934754896282], 'mean_diff': -0.04770671782897984, 'std_diff': 0.010472060697211077, 'n_folds_better': 0, 'n_folds_worse': 5}

### H_eligible_longitudinal_no_schedule_no_missingness
- folds: [0.5245011653686544, 0.5658384309768556, 0.5291089108910891, 0.5364702252391237, 0.5730675628693939]
- paired diff vs frozen: {'per_fold': [-0.0402478540162583, -0.04496436904836987, -0.033097595473833064, -0.011107682813946362, -0.02787113222853177], 'mean_diff': -0.03145772671618787, 'std_diff': 0.011742000182467013, 'n_folds_better': 0, 'n_folds_worse': 5}

### I_missingness_only_diagnostic
- folds: [0.4883747370814621, 0.5616131676861954, 0.4778217821782178, 0.4953409441530392, 0.5175281029087959]
- paired diff vs frozen: {'per_fold': [-0.07637428230345061, -0.049189632339030065, -0.0843847241867044, -0.05223696390003085, -0.08341059218912972], 'mean_diff': -0.06911923898366913, 'std_diff': 0.015310871310992713, 'n_folds_better': 0, 'n_folds_worse': 5}

### J_visit_schedule_only_diagnostic
- folds: [0.5905008242851458, 0.5234912026234471, 0.5216124469589816, 0.47025609379821043, 0.5241916792212308]
- paired diff vs frozen: {'per_fold': [0.0257518049002331, -0.0873115974017784, -0.04059405940594063, -0.07732181425485962, -0.07674701587669486], 'mean_diff': -0.051244536407808086, 'std_diff': 0.04164877669970096, 'n_folds_better': 1, 'n_folds_worse': 4}

### L_clean_eligible_combined
- folds: [0.5543459723722358, 0.6117487544932837, 0.5605091937765205, 0.5564023449552608, 0.5977517672963263]
- paired diff vs frozen: {'per_fold': [-0.010403047012676914, 0.0009459544680582299, -0.001697312588401667, 0.008824436902190702, -0.0031869278015993485], 'mean_diff': -0.0011033792064857994, 'std_diff': 0.006227986096856317, 'n_folds_better': 2, 'n_folds_worse': 3}

### S1_audit_minus_schedule
- folds: [0.5728781763401739, 0.594658510437031, 0.5718246110325318, 0.5833076211045973, 0.618032216942867]
- paired diff vs frozen: {'per_fold': [0.008129156955261174, -0.01614428958819447, 0.009618104667609595, 0.03572971305152728, 0.017093521844941395], 'mean_diff': 0.010885241386228994, 'std_diff': 0.016706811186659492, 'n_folds_better': 4, 'n_folds_worse': 1}

### S2_audit_minus_missingness
- folds: [0.5819168893184015, 0.5873431292173803, 0.5786138613861386, 0.5751002776920704, 0.6169312782477692]
- paired diff vs frozen: {'per_fold': [0.017167869933488733, -0.023459670807845168, 0.016407355021216374, 0.027522369639000344, 0.01599258314984353], 'mean_diff': 0.010726101387140762, 'std_diff': 0.017619821240706136, 'n_folds_better': 4, 'n_folds_worse': 1}

### S3_audit_minus_schedule_missingness
- folds: [0.5736740378602695, 0.5905593744087785, 0.5712022630834512, 0.5812095032397409, 0.6158303395526712]
- paired diff vs frozen: {'per_fold': [0.00892501847535676, -0.020243425616446986, 0.008995756718529035, 0.033631595186670804, 0.014891644454745556], 'mean_diff': 0.009240117843771035, 'std_diff': 0.017299261573522816, 'n_folds_better': 4, 'n_folds_worse': 1}

### S4_audit_minus_schedule_missingness_proxy_sparse
- folds: [0.5543459723722358, 0.6117487544932837, 0.5605091937765205, 0.5564023449552608, 0.5977517672963263]
- paired diff vs frozen: {'per_fold': [-0.010403047012676914, 0.0009459544680582299, -0.001697312588401667, 0.008824436902190702, -0.0031869278015993485], 'mean_diff': -0.0011033792064857994, 'std_diff': 0.006227986096856317, 'n_folds_better': 2, 'n_folds_worse': 3}
