# Clinical Feature Analysis (aggregate)

## Baseline distributions (training, 1,146 patients)
- STUDYTYPE: all 2.
- PROGRESS: 606 events (52.9%), 540 censored.
- Event times: 100–2,035 days; censoring: 100–2,515 days.
- 204 of 295 baseline columns have at least one blank (sparse category flags).
- 60 columns all-zero/all-blank in training.

## Longitudinal coverage
- VS: 1,120 patients (97.7%); ECOG: 1,041 (90.8%); ECG: 930 (81.2%); QS1: 889; QS2: 887; PriorMED: 622; PriorRAD: 600; PriorSUR: 725.

## ECG extremes
- QTCFTIME 330.2–952.9; QRS 7–456; PR 50–882; RR 105–1680; HR 42–146.
- QRS/PR structurally missing for STUDYTYPE 1.

## Note
All statistics are aggregate; no patient-level data committed. Detailed EDA to be extended in Kaggle notebooks.