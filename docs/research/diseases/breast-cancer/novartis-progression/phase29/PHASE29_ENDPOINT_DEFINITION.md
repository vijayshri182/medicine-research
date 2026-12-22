# Phase 29 — Endpoint Definition

## Dataset-documented endpoint (VERIFIED_FROM_DATASET_DOCUMENTATION)
- `PROGRESS = 1`: documented disease progression.
- `PROGRESS = 0`: right-censored without documented progression.
- `PROGRESSDAY`: target days from Baseline to progression or censoring (`> 99`).
- Higher prediction = higher risk of disease progression (shorter expected `PROGRESSDAY`).

## What is NOT verified
- RECIST criteria: **UNRESOLVED** (not stated on Kaggle page).
- Radiologic vs clinical vs investigator-assessed progression: **UNRESOLVED**.
- Composite endpoint: **UNRESOLVED**.
- PFS terminology: **NOT SUPPORTED as official dataset term**. Some third-party summaries say "PFS", but dataset text says "disease progression"/"progression or censoring". Do not label as PFS without primary protocol.

## Conclusion
Endpoint is **documented disease progression (as labeled)** with right-censoring for no documented progression. Exact clinical criteria remain unresolved.
