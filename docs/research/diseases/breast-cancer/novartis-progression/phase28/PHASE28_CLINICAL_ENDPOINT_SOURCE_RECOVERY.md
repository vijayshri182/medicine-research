# Phase 28 — Clinical Endpoint Source Recovery

## Source inspected (public)
- Kaggle dataset page: https://www.kaggle.com/competitions/novartis-breastcancer/data (as recorded in Phase 24).

## Claims
| Claim | Status | Evidence |
|---|---|---|
| PROGRESS=1 = documented disease progression | VERIFIED_FROM_DATASET_DOCUMENTATION | Kaggle data page |
| PROGRESS=0 = right-censored without documented progression | VERIFIED_FROM_DATASET_DOCUMENTATION | Kaggle data page |
| PROGRESSDAY = days from Baseline (treatment start, Day 0), >99 | VERIFIED_FROM_DATASET_DOCUMENTATION | Kaggle data page |
| Day-99 landmark usage | VERIFIED_FROM_DATASET_DOCUMENTATION / PROJECT_CONVENTION_ONLY | Kaggle data / project design |
| Exact progression criteria (RECIST/clinical/radiologic) | UNRESOLVED | No primary protocol recovered |
| Death handling (event vs censoring vs competing risk) | UNRESOLVED | No primary protocol recovered |
| Detailed censoring reasons | UNRESOLVED | No primary protocol recovered |
| Type 1/2 ascertainment/endpoint equivalence | UNRESOLVED | Train all Type 2; test 3/3 unlabeled |

## Conclusion
Endpoint **partially documented, not clinically certified**. No RECIST/PFS/OS claim. Original protocol not recovered in this pass.
