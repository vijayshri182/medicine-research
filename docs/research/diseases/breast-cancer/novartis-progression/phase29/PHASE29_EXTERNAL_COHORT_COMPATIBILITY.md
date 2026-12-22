# Phase 29 — External Cohort Compatibility

## Hard gates
- Endpoint definition match: REQUIRED for direct validation.
- Time-origin/landmark compatibility: REQUIRED for direct validation.

## Compatibility matrix
| Dimension | Novartis | TCGA-BRCA | METABRIC |
|---|---|---|---|
| Endpoint | Documented disease progression; death handling unknown | PFI composite incl. death with tumor | OS (main); others unclear |
| Time origin | Treatment start Day 0; Day-99 landmark | Diagnosis | Diagnosis |
| Censoring | Right-censored without documented progression (details unknown) | Alive without NTE or died without tumor censored | OS censoring (alive) |
| Population | Advanced BC, ribociclib-based | Primary invasive BC, mixed treatment | Primary BC, historical mixed treatment |
| Treatment | Ribociclib-based | Heterogeneous | Heterogeneous |
| Covariates | Day-99 clinical/labs/AE/PRO/med history | Clinical/genomic (partial overlap) | Clinical/genomic (partial overlap) |
| Follow-up support | Median ~772.5d; max ~2515d | BRCA median follow-up reported in TCGA-CDR | Long OS follow-up |
| Provenance/access | Kaggle anonymized competition data | GDC/dbGaP controlled components | Public cBioPortal |
| Direct validation | N/A | **NO (hard-gate fail)** | **NO (hard-gate fail)** |

## Endpoint class compatibility
- Exact documented progression: only same-definition cohort.
- PFS/TTP/recurrence/DFS/EFS/OS: **not interchangeable** without explicit mapping and clinical justification.
