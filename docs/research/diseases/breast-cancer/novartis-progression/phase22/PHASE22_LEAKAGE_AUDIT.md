# Phase 22 — Leakage Audit

## Prediction-time boundary
- Intended prediction time: Day 99 window end / baseline+early follow-up as defined by competition data.
- Longitudinal engineering uses `cutoff_day=99.0` in code.
- Labels PROGRESS/PROGRESSDAY excluded from features.

## Findings
| Area | Result | Evidence | Risk |
|---|---|---|---|
| Direct outcome leakage | PASS | PROGRESS/PROGRESSDAY excluded; pipeline guards | Low |
| Patient ID leakage | PASS (static) | USUBJID not in feature matrix; GroupKFold by USUBJID | Low |
| Fold preprocessing leakage | PASS (code) | prepare_fold fits maps/imputer on train fold only | Low |
| Visit/schedule features | AUDIT_ONLY | 25 features (n_obs/last_day/first_day etc.) | Medium |
| Missingness indicators | CONDITIONAL/AUDIT_ONLY | 6 features | Medium |
| Sparse AE/CTC/MH/SAE/CM category blocks | AUDIT_ONLY | present in audit; timing/provenance uncertain | Medium/High |
| Phase 10 proxy fields | AUDIT_ONLY | HISTGRAD/RECSTATUS/META/METALOC in audit | Medium |
| Type 1 validation leakage claim | N/A | no labeled Type 1 train rows | High if claimed |

## Conclusion
No direct label/ID leakage found. Main risks are process/schedule/missingness/provenance features in the 414 audit set; they can inflate CV without reliable clinical generalization.
