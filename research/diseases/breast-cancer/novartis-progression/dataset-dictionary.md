# Dataset Dictionary

## Baseline table (train.csv / test.csv)
- `USUBJID` — patient identifier (opaque key; links all tables).
- `STUDYTYPE` — study type (1 or 2). Training only contains 2.
- Demographics/clinical: `ETHNIC`, `MENOSTAT`, `AGEGROUP`, `STAGEINIT`, `STAGEINITDAY`, `STAGEBSL`, `META`, `LOC`, `METALOC1..6`, `RECSTATUS1..3`, `HISTGRAD`.
- Adverse events: `AEACNRIB`, `SAECOUNT`, `SAESOC_*`, `SAEHLG_*`.
- CTC: `CTCCOUNT`, `CTCSOC_*`, `CTCHLG_*`.
- Medical history: `MHCOUNT`, `MHSOC_*`, `MHHLG_*`.
- Concomitant meds: `CMCOUNT`, `CMATC_*`.
- Therapies: `THERAPY1..5` (THERAPY5 all-zero in training; alias columns sparse).
- Targets (train only): `PROGRESS`, `PROGRESSDAY`.

## Longitudinal tables
- `VS.csv`: `VSTESTDAY`, `HRTRATE`, `DIABP`, `SYSBP`, `WEIGHT`, `HEIGHT`.
- `ECOG.csv`: `ECOGDAY`, `ECOG`.
- `ECG.csv`: `ECGDAY`, `QTCFTIME`, `QTINTERV`, `QTINTERCAT`, `QRSINTERV`, `PRINTERV`, `RRINTERV`, `EGHEARTRAT`. `QRSINTERV`/`PRINTERV` structurally unavailable for STUDYTYPE 1.
- `QS1.csv`: `QSDAY`, `SCORE1`, `SCORE2`, `SCORE3`.
- `QS2.csv`: `QSDAY`, `SCORE4`, `SCORE5`.
- `PriorMED.csv`: `PTMEDNAM`, `PTMEDSTARTDAY`, `PTMEDENDDAY`, `PTMEDSET`, `PTMEDBRESP`, `PTMEDREAS`.
- `PriorRAD.csv`: `RADIOSTARTDAY`, `RADIOENDDAY`, `RADIOSET`, `RADIOLOC`.
- `PriorSUR.csv`: `SURGERYDAY`, `SURGERYRESIDIS`.

## Day-99 restriction
All features must use only information available through Day 99. Longitudinal observations with day > 99 are excluded. Prior-history records are included based on start/end relative to Day 99 (to be specified in feature-engineering.md).

## Missingness taxonomy
Distinguish: zero (true zero), missing (not recorded), not applicable (structurally absent), masked (de-identification), structurally unavailable (e.g., QRS/PR for type 1). Never blanket-impute blanks to zero.