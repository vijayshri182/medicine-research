# Phase 22 — Feature Provenance

Rule-based inventory (conservative). Uncertain meanings marked UNKNOWN/CONDITIONAL; no clinical meaning inferred from name alone.
- Total audit features inventoried: 414
- Eligibility counts: {'CONDITIONAL': 115, 'AUDIT_ONLY': 299}
- Group counts: {'administrative_provenance': 1, 'baseline_clinical_demographic': 3, 'tumour_disease': 4, 'tumour_disease_or_baseline_risk_proxy': 11, 'sparse_history_category': 263, 'treatment_related': 5, 'visit_schedule': 25, 'laboratory_measurement_longitudinal': 59, 'clinical_status_longitudinal': 5, 'missingness_indicator': 6, 'treatment_history': 7, 'patient_reported_measurement_longitudinal': 25}

## Key findings
- Schedule/process features (AUDIT_ONLY): 25 (n_obs/qs_n_obs/qs2_n_obs/last_day/first_day etc.). Risk: visit intensity/recording process proxy.
- Missingness-indicator features: 6. Risk: missingness may encode process/outcome ascertainment.
- Sparse AE/CTC/MH/SAE/CM category blocks present in audit (AUDIT_ONLY). Timing/provenance uncertain (Phase 14).
- Phase 10 missingness-risk proxies present in audit (AUDIT_ONLY): HISTGRAD, RECSTATUS1-3, META, METALOC1-6.
- Unverified count columns (SAECOUNT/CTCCOUNT/AEACNRIB/MHCOUNT/CMCOUNT) remain excluded by code from audit build.
- No direct USUBJID in model matrix. STUDYTYPE constant within labeled train (Type 2 only).

## Full inventory
See `artifacts/local/phase22/phase22_feature_inventory.csv` (gitignored) and JSON.
