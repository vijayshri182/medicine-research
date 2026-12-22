# Phase 30 — Dataset Provenance Fingerprint

## Source (INSPECTED, Kaggle data page/rules)
- Title: Novartis - Breast Cancer Progression Prediction.
- Sponsor: Novartis (Kaggle organization).
- Rules: Competition Data provided by Competition Sponsor fully anonymized; de-anonymization prohibited.

## Fingerprint (non-sensitive metadata)
| Field | Value |
|---|---|
| Dataset title | Novartis - Breast Cancer Progression Prediction |
| Population | Advanced breast cancer patients treated on Ribociclib-based regimens |
| Study types | STUDYTYPE=2 observational registry; STUDYTYPE=1 interventional clinical trial |
| Train | 1,146 observational patients (STUDYTYPE=2) with PROGRESS/PROGRESSDAY |
| Hidden test | ~920 (~574 STUDYTYPE=2, ~346 STUDYTYPE=1); download 6 synthetic placeholders |
| Time origin | Treatment start (Baseline, Day 0) |
| Landmark | Day-99 landmark risk set (PROGRESSDAY>99); features <=99 |
| Endpoint | PROGRESS 1=documented disease progression, 0=right-censored without documented progression |
| Target time | PROGRESSDAY days from Baseline to progression or censoring |
| ID format | USUBJID 16-char lowercase hex (anonymized) |
| Tables | train/test + VS, ECOG, ECG, QLQ-C30, QLQ-BR23, prior medication/radiotherapy/surgery |
| Feature shift | 60 trial-specific alias columns all-zero in train (Type 2) active in Type 1; QRSINTERV/PRINTERV missing for Type 1 in ECG |
| Demographics | ETHNIC 1=Caucasian,2=Black,3=Asian,97=Unknown,98=Other; MENOSTAT 1=pre/peri 2=post; AGEGROUP 1-5 |
| Terminology | "real-world data from routine care" vs "tightly controlled clinical trials"; "ribociclib-based regimens" |

## Distinctive search terms used
ribociclib advanced breast cancer observational registry interventional clinical trial Day 99 landmark PROGRESSDAY documented disease progression QLQ-C30 QLQ-BR23 EORTC.
