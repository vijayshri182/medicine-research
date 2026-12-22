# Phase 32 — Schema and Data Quality Audit (Aggregate)

## Main tables
| Metric | Value |
|---|---:|
| Train rows | 1146 |
| Test rows (public placeholder) | 6 |
| Sample submission rows | 6 |
| Train cols | 295 |
| Test cols | 293 |
| Train STUDYTYPE | {2: 1146} |
| Test STUDYTYPE | {1: 3, 2: 3} |
| Train unique USUBJID | 1146 |
| Test unique USUBJID | 6 |
| Duplicate USUBJID rows (train/test) | 0 / 0 |
| Train-test ID overlap | 0 |
| PROGRESS present (train/test) | True / False |
| PROGRESSDAY present (train/test) | True / False |
| PROGRESS counts | {0: 540, 1: 606} |
| PROGRESSDAY min/median/max | 100 / 772.5 / 2515 |
| PROGRESSDAY > 99 for all train | True |
| Feature cols same (excluding targets) | True |
| Test-only cols | [] |
| Train-only cols | [PROGRESS, PROGRESSDAY] |

## Longitudinal tables (rows)
| Table | Train rows | Test rows |
|---|---:|---:|
| ECG.csv | 2324 | 6 |
| ECOG.csv | 4311 | 7 |
| PriorMED.csv | 1180 | 4 |
| PriorRAD.csv | 738 | 3 |
| PriorSUR.csv | 909 | 4 |
| QS1.csv | 1336 | 6 |
| QS2.csv | 1335 | 6 |
| VS.csv | 4632 | 8 |

## Quality/linkage checks (aggregate)
- No duplicate USUBJID in train/test main tables.
- No train-test ID overlap.
- All train PROGRESSDAY > 99 (landmark-consistent).
- Test placeholder has both STUDYTYPE 1 and 2 (3/3).
- ECG QRSINTERV/PRINTERV all missing for Type 1 test rows (present for Type 2) — consistent with documented study shift.
- 4 columns zero in train but nonzero in Type 1 test (sample: SAEHLG_10, CMATC_2, CMATC_3, THERAPY5) — confirms study-shift signal.

## Limitations
- Public test is 6-row synthetic placeholder; hidden ~920-row test not accessible.
- No row-level data exposed.
