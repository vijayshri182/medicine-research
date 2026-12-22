# Phase 29 — METABRIC Assessment

## Sources (INSPECTED)
- cBioPortal study page: https://www.cbioportal.org/study/clinicalData?id=brca_metabric
- Public clinical file mirror: https://github.com/jmzeng1314/METABRIC/blob/master/brca_metabric/data_clinical_patient.txt
- Curtis et al. Nature 2012 / Pereira et al. Nat Commun 2016 (references listed by cBioPortal)

## Observed endpoints (PARTIALLY_VERIFIED from public metadata/mirror)
- OS_MONTHS / OS_STATUS (overall survival) present.
- VITAL_STATUS present.
- No documented `PROGRESS`/progression endpoint matching Novartis definition visible in inspected mirror file.
- cBioPortal supports RFS/DFS/PFS fields in general, but study-specific availability varies; METABRIC canonical public fields are OS-focused.

## Compatibility vs Novartis
| Dimension | METABRIC | Novartis | Match |
|---|---|---|---|
| Endpoint | OS (confirmed); recurrence/progression not confirmed as matching | Documented disease progression | DIFFERENT_ESTIMAND / INSUFFICIENT_INFORMATION for progression |
| Time origin | Diagnosis (common METABRIC convention) | Treatment start Day 0, Day-99 landmark | MISMATCH |
| Population | Primary breast tumors (UK cohort, older era) | Advanced BC ribociclib-treated | MISMATCH |
| Treatment | Mixed historical treatments | Ribociclib-based | MISMATCH |
| Covariates | Clinical/genomic (ER/PR/HER2/age/stage etc.) | Novartis Day-99 tables | PARTIAL/PROXY |
| Access | Public via cBioPortal/download | Kaggle | Public metadata accessible |

## Suitability
**DIFFERENT_ESTIMAND / UNSUITABLE for direct progression validation.** Possible separate OS/prognostic-factor research question only.
