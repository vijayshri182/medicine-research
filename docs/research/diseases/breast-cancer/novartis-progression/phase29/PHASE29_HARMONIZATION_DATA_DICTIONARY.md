# Phase 29 — Harmonization Data Dictionary (Draft)

Draft target schema for *future* external validation (no fake records populated).

| Variable | Definition | Type | Allowed values | Source | Transform | Missingness | Risk |
|---|---|---|---|---|---|---|---|
| patient_id_pseudo | Pseudonymous patient key | string | non-empty | cohort | hash/pseudonymize | not allowed | linkage/privacy |
| cohort_id | Cohort/study identifier | string | e.g. NOVARTIS, TCGA_BRCA | metadata | constant | not allowed | none |
| study_type | Study design/type | string/cat | trial/registry/observational/unknown | source | map | unknown allowed | comparability |
| time_origin | Baseline definition | string | treatment_start/diagnosis/other | protocol | map | not allowed | hard gate |
| landmark_days | Landmark days from origin | number | >=0 | protocol | set | allowed if none | estimand |
| event_progression | Documented progression event | int | 0/1 | outcome | map | not allowed | endpoint mismatch |
| event_time_days | Days origin->event/censor | number | >0 | outcome | convert units | not allowed | unit/origin mismatch |
| censor_reason | Censoring reason | string | admin/lost_followup/withdrawal/no_progression/death/unknown | source | map | unknown common | major |
| death_indicator | Death observed | int | 0/1/unknown | source | map | unknown allowed | competing risk |
| death_with_tumor | Death with tumor | int | 0/1/unknown | source | map | unknown allowed | PFI mismatch |
| followup_days | Follow-up duration | number | >=0 | source | convert | allowed | support |
| age | Age at baseline | number | years | clinical | harmonize | indicator | definition |
| er_status/pr_status/her2_status | Receptor status | cat | pos/neg/unknown | clinical | map | unknown | assay differences |
| stage | Disease stage | cat | cohort-specific | clinical | map | unknown | staging system |
| treatment_ribociclib | Ribociclib-based treatment | int | 0/1/unknown | treatment | map | unknown | population |
| feature_window_end_days | Last feature day | number | e.g. 99 | protocol | set | required | leakage |
| missingness_flags | Per-feature missing indicator | int | 0/1 | derived | compute | n/a | artifact |

All fields require provenance and units before use.
