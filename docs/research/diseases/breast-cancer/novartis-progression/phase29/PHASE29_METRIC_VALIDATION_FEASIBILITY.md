# Phase 29 — Metric Validation Feasibility

## Environment (INSPECTED)
- scikit-survival: **not installed**.
- lifelines present (used). No env changes allowed.

## Feasibility
| Capability | Status |
|---|---|
| IPCW Brier (current implementation) | Available; synthetically/manually validated; library equivalence blocked. |
| Time-dependent AUC | BLOCKED (needs sksurv or validated implementation). |
| Independent IPCW Brier comparison (sksurv) | BLOCKED. |
| Competing-risk metrics | BLOCKED/not applicable until death-handling/competing-risk endpoint resolved. |

No unvalidated AUC implemented. No model training.
