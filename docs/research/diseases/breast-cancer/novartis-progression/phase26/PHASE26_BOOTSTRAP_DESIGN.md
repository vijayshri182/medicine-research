# Phase 26 — Bootstrap Design

## A. OOF paired patient bootstrap (EXECUTED)
- Population: 1146 pooled OOF patients (one per patient per horizon) from 5-fold GroupKFold.
- Resampling: patients with replacement, n=1146 per replicate, 500 replicates, seed=42.
- Pairing: CoxPH and KM predictions kept together per patient.
- Censoring: original training-fold censoring KM reused per patient's fold (no refit).
- Statistic: fold-weighted IPCW Brier delta (CoxPH-KM), aggregated across folds.
- Reports: point estimate, bootstrap mean/std, 95% percentile CI, P(delta<0).

**Limitation:** conditional on fixed OOF predictions. Does NOT capture model-training variability, preprocessing refit variability, or censoring-model refit variability. Not a full-pipeline uncertainty estimate.

## B. Full-pipeline patient bootstrap (BLOCKED/PROPOSED)
Would resample patients, rebuild folds/preprocessing, refit CoxPH+KM+censoring per replicate, evaluate on held-out. Requires duplicate-patient leakage guards and higher runtime. Not executed in this pass. 

## Interpretation guard
CI excluding zero under design A is **not** proof of statistical significance of the full modeling procedure.