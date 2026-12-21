# Phase 23 — Research Verdict

## Question
Can the project currently support reliable survival-probability evaluation, not just risk ranking?

## Verdict
**Partially (research-grade, limited).**

### Supported
- Internal **risk-ranking** evaluation (Harrell C-index) for Type 2 labeled cohort is reproducible with patient-level GroupKFold and fold-contained preprocessing.
- Endpoint/censoring/event support is quantified (1146 Type 2; 606 events, 540 censored; median 772.5 days).
- Historical feature-count discrepancy resolved as **naming/label error** in Phase 21 (actual executed matrices were 403/414 in both Phase 21 and Phase 22; CV identical).
- IPCW Brier score utility implemented and synthetic-tested (feasible for 365d/730d research evaluation with fold-contained censoring model).

### Not supported / blocked
- **Clinically certified estimand:** endpoint origin/definition not fully documented in local sources.
- **Reliable absolute survival-probability calibration claim:** not established; no integrated horizon-specific calibration report with IPCW Brier/time-dependent AUC across candidates.
- **External validation:** not feasible with available evidence/access.
- **Type 1 supervised validation:** impossible (0 labeled Type 1 rows).
- **Kaggle submission:** not authorized.

## Bottom line
The project can support **limited internal Type 2 risk-ranking evidence**. It cannot yet claim reliable, clinically meaningful survival-probability evaluation or generalizable performance.
