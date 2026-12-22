# Phase 28 — IPCW Independent Validation

## C1 Mathematical/code audit (EXECUTED)
- Censoring KM fit on training fold only (`train_time/train_event`/`train_weights`). Correct.
- Event weight uses `G(T_i-)` (`left_limit=True`). Correct.
- At-risk-beyond-horizon uses `G(h)` (`left_limit=False`). Correct.
- Censored-before-horizon excluded (weight 0). Correct.
- No-censoring case reduces to plain Brier (tested). Correct.
- Added optional `train_weights` for censoring KM; default None preserves behavior.

## C2 Synthetic validation (EXECUTED)
- Weighted KM equals duplicated-row KM (max abs diff <1e-10).
- Weighted IPCW equals duplicated-train-row IPCW (abs diff <1e-10).
- No-censoring equals plain Brier. Tied event/censoring handled with left-limit. All-censored-before-horizon unsupported.

## C3 Library comparison
**BLOCKED.** scikit-survival not installed; no env-changing install.

## Verdict
**PARTIALLY_VALIDATED** (manual/synthetic/code audit). Library equivalence: **BLOCKED**.
