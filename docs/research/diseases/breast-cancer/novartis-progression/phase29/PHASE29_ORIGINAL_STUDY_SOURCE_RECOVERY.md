# Phase 29 — Original Study Source Recovery

## Starting point (INSPECTED)
Kaggle data page: https://www.kaggle.com/competitions/novartis-breastcancer/data

## Recovered public facts (VERIFIED_FROM_DATASET_DOCUMENTATION)
- Dataset: advanced breast cancer patients treated on ribociclib-based regimens across an observational registry (`STUDYTYPE=2`) and an interventional clinical trial (`STUDYTYPE=1`).
- All patients in Day-99 landmark risk set (`PROGRESSDAY > 99`); all features stop at Day 99.
- Training: 1,146 observational patients (`STUDYTYPE=2`) with `PROGRESS`, `PROGRESSDAY`.
- Hidden test: ~920 patients (about 574 registry, ~346 trial) per overview/third-party snapshots; download contains 6 synthetic placeholder rows.
- `PROGRESS`: `1` = documented disease progression, `0` = right-censored without documented progression.
- `PROGRESSDAY`: days from Baseline to progression or censoring (`> 99`).
- `*DAY` columns relative to treatment start (Baseline, Day 0).

## Original protocol/study identity (UNRESOLVED)
- No original study name, protocol number, SAP, CRF, or ClinicalTrials.gov ID is published on the Kaggle data page.
- Kaggle rules state competition data provided by sponsor is fully anonymized.
- Web search found Novartis ribociclib observational/trial studies (e.g., RIBANNA, NCT05697146) but **no verifiable link** to this anonymized Kaggle dataset. These are context only, not source-of-truth for this dataset.

## Evidence classification
- Dataset-level endpoint/time-origin/landmark: VERIFIED_FROM_DATASET_DOCUMENTATION.
- Original trial protocol/criteria/death handling/censoring reasons: UNRESOLVED.
