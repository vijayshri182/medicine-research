# Phase 23 — Censoring and Event-Support Audit

## Data (local train.csv, n=1146, STUDYTYPE=2 only)
- Total patients: 1146
- Events (PROGRESS==1): 606 (52.88%)
- Censored (PROGRESS==0): 540 (47.12%)
- PROGRESSDAY min/Q1/median/Q3/max: 100 / 360.5 / 772.5 / 1446.0 / 2515.0 days
- Missing/invalid times: none observed in PROGRESSDAY/PROGRESS (numeric, non-null).

## Horizon support (observed)
| Horizon (days) | Events before/at | Censored before/at | At risk >= horizon | KM censoring survival G(h)=P(C>h) | Support note |
|---:|---:|---:|---:|---:|---|
| 180 | 68 | 45 | 1033 | 0.959 | Low event count; early horizon |
| 365 | 196 | 95 | 856 | 0.910 | Moderate support |
| 540 | 294 | 128 | 726 | 0.873 | Moderate support |
| 730 | 382 | 162 | 602 | 0.830 | Good support |
| 1095 | 501 | 215 | 430 | 0.747 | Moderate/declining risk set |

Notes: G(h) estimated by KM on censoring indicator (1-PROGRESS) over full train; for fold-level IPCW, G must be fit on training fold only.

## Study-wise support
- STUDYTYPE=2: all 1146 labeled rows.
- STUDYTYPE=1: 0 labeled rows (cannot audit event/censoring support).

## Assessment
- Event/censoring balance is adequate for internal risk-ranking (C-index) on Type 2.
- Censoring is substantial (47%) and increases over time; IPCW metrics are feasible only with explicit censoring-model assumptions and stable weights.
- No Type 1 support for endpoint/censoring validation.
