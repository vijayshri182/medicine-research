# Phase 24 — Endpoint Source Recovery

## Source inspected (primary dataset documentation)
- Kaggle competition data page: `https://www.kaggle.com/competitions/novartis-breastcancer/data` (accessed 2026-12-21 via `https://r.jina.ai/http://www.kaggle.com/competitions/novartis-breastcancer/data`).

## Verified findings (from dataset documentation)
| Item | Finding | Classification |
|---|---|---|
| Event (`PROGRESS`) | `1` = documented disease progression, `0` = right-censored without documented progression. `train.csv` only. | VERIFIED_FROM_DATASET_DOCUMENTATION |
| Time (`PROGRESSDAY`) | Target days from Baseline to progression or censoring (`> 99`). `train.csv` only. | VERIFIED_FROM_DATASET_DOCUMENTATION |
| Time origin | Baseline = treatment start (Day 0). `*DAY` columns are days relative to treatment start. | VERIFIED_FROM_DATASET_DOCUMENTATION |
| Landmark/cutoff | Day-99 landmark risk set (`PROGRESSDAY > 99`); all features stop at Day 99. | VERIFIED_FROM_DATASET_DOCUMENTATION |
| Censoring | Right-censored without documented progression (per PROGRESS definition). | VERIFIED_FROM_DATASET_DOCUMENTATION |
| Population | Advanced breast cancer patients treated on Ribociclib-based regimens; observational registry (`STUDYTYPE=2`) and interventional clinical trial (`STUDYTYPE=1`). Train has 1,146 STUDYTYPE=2 with outcomes. Hidden test ~920 (~574 type2, ~346 type1). | VERIFIED_FROM_DATASET_DOCUMENTATION |
| Prediction target semantics | Higher prediction = shorter expected progression-free survival. | VERIFIED_FROM_DATASET_DOCUMENTATION |

## Inferred / unresolved
| Item | Finding | Classification |
|---|---|---|
| Whether progression is RECIST/radiographic/clinical composite | Not specified on data page. | UNRESOLVED |
| Whether death is event/censoring/competing risk | Not specified. | UNRESOLVED |
| Exact censoring reasons (lost to follow-up, admin censoring, etc.) | Not specified beyond “right-censored without documented progression”. | UNRESOLVED |
| Study protocol / eligibility criteria / assessment schedule | Not recovered from local repo; Kaggle page gives high-level context only. | UNRESOLVED |
| Difference in endpoint ascertainment between STUDYTYPE 1 and 2 | Not specified. | UNRESOLVED |

## Conclusion
Endpoint/time origin/censoring are **defined for the competition dataset** (documented progression vs right-censored without documented progression; days from Baseline/treatment start; Day-99 landmark). Full clinical protocol-level certification (progression criteria, death handling, assessment schedule) remains **blocked** by missing primary study protocol/data dictionary.