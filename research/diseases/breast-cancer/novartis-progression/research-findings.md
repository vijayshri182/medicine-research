# Research Findings and Limitations

## Findings (methodological)
- Training cohort is entirely STUDYTYPE 2; 606 events / 540 censored.
- 60 baseline columns are all-zero in training (alias categories + THERAPY5), potentially active in STUDYTYPE 1.
- QRSINTERV/PRINTERV structurally unavailable for STUDYTYPE 1.
- ECG extremes suggest data-quality issues requiring handling.
- Longitudinal coverage varies (VS 97.7% to PriorRAD 52.4% of patients).

## Limitations
- No labelled STUDYTYPE 1 data; type-1 performance unvalidated.
- Visible test has 6 placeholder rows; real cohort ~920.
- CV metrics are type-2 only and may not transfer.
- Baseline imputation in notebooks is provisional.
- Leaderboard performance is not clinical evidence.

## Open items
- Run Kaggle notebooks and record real CV/submission metrics.
- Verify domain-stratified C-index weighting against official docs.
- Verify collection windows for SAECOUNT/CTCCOUNT before including.