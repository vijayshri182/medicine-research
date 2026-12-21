# Phase 23 — Endpoint and Estimand Certification

## Sources inspected
- Local competition data: `novartis-breastcancer/train.csv`, `test.csv`, `sample_submission.csv` (gitignored; no patient-level values reported).
- Pipeline/code: `src/novartis_bc/pipeline.py`, `src/novartis_bc/validation/metrics.py`, `src/novartis_bc/features/engineering.py`, `src/novartis_bc/submission/validator.py`.
- Project docs/memory: `docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FINAL_SCIENTIFIC_VALIDATION.md`, Phase 20/21/22 docs.

No standalone data dictionary file was found in the local dataset folder.

## Observed endpoint fields
- `PROGRESS` (train): binary {0,1}. Observed rate 0.5288 (606/1146). Interpreted in project as event indicator (1=progression event, 0=censored/non-event).
- `PROGRESSDAY` (train): numeric days, min 100, median 772.5, max 2515. Interpreted as time from baseline/origin to progression or censoring.
- Test set contains no `PROGRESS`/`PROGRESSDAY`.

## Estimand (as implemented)
- **Target:** time-to-progression-like survival outcome (right-censored).
- **Event:** `PROGRESS==1` at `PROGRESSDAY`.
- **Censoring:** `PROGRESS==0` at `PROGRESSDAY` (right-censoring assumption).
- **Time origin:** not explicitly documented in local data dictionary; code treats `PROGRESSDAY` as the analysis time variable. Day-99 feature engineering window implies a baseline/early-treatment observation window, but the exact clinical origin (randomization, treatment start, diagnosis, etc.) is **not independently verifiable from local files**.
- **Population:** adult breast-cancer competition cohort as provided; labeled train is STUDYTYPE=2 only (n=1146). STUDYTYPE=1 appears only in unlabeled test (n=3).
- **Prediction-time boundary (code):** features restricted to Day 99 cutoff for longitudinal engineering (`cutoff_day=99.0`); raw baseline columns are used as provided.

## Ambiguities / limits
- Exact clinical definition of “progression” and censoring rules are not documented in local repo files.
- Exact time origin (day 0) is not documented locally.
- No independent adjudication/competing-risk information available.
- Type 1 cohort semantics unavailable for supervised validation.

## Certification statement
The project can support **research-grade internal risk-ranking evaluation** for the observed Type 2 cohort under the assumed right-censored PROGRESS/PROGRESSDAY endpoint. It **cannot** support a fully certified clinical estimand claim without external source documentation confirming endpoint definition, origin, and censoring rules.
