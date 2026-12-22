# Phase 29 — TCGA-BRCA Assessment

## Sources (INSPECTED)
- GDC project page: https://portal.gdc.cancer.gov/projects/TCGA-BRCA (1098 cases; controlled access via dbGaP phs000178)
- Liu et al., Cell 2018 TCGA-CDR: https://www.cell.com/cell/fulltext/S0092-8674(18)30229-0
- GDC clinical data standardization: https://gdc.cancer.gov/about-data/gdc-data-processing/clinical-data-standardization

## Relevant endpoint (VERIFIED_FROM_PEER_REVIEWED_PUBLICATION)
Liu et al. define PFI: period from date of diagnosis until first occurrence of a new tumor event (NTE), including progression of disease, locoregional recurrence, distant metastasis, new primary tumor, or death with tumor. Patients alive without these event types, or died without tumor were censored. Recommended over OS for many TCGA contexts due to follow-up.

## Compatibility vs Novartis
| Dimension | TCGA-BRCA | Novartis | Match |
|---|---|---|---|
| Endpoint | PFI (composite NTE incl. death with tumor) | Documented disease progression; death handling unknown | DIFFERENT_ESTIMAND / POTENTIAL_PROXY |
| Time origin | Diagnosis (GDC convention) | Treatment start (Baseline Day 0), Day-99 landmark | MISMATCH (hard gate) |
| Population | Primary breast invasive carcinoma (TCGA cohort) | Advanced BC treated with ribociclib-based regimens | MISMATCH |
| Treatment | Mixed/heterogeneous | Ribociclib-based | MISMATCH |
| Covariates | Clinical + genomic; not Novartis Day-99 feature set | Novartis-specific clinical/AE/PRO/med tables | PARTIAL/PROXY at best |
| Access | Open/controlled mix; dbGaP for controlled | Kaggle competition data | Feasible metadata/public-subset access; controlled parts restricted |

## Suitability
**DIFFERENT_ESTIMAND / POTENTIAL_PROXY** for a separate survival research question (not direct validation of Novartis progression model). Hard gates fail (endpoint, time origin, population/treatment).
