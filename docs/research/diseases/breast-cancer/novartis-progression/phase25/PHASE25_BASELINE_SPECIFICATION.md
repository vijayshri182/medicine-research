# Phase 25 — Baseline Specification

## Baseline A (executed)
- **Name:** Training-fold Kaplan–Meier baseline
- **Fit:** `lifelines.KaplanMeierFitter().fit(y_time[train], event_observed=y_event[train])` per fold only.
- **Prediction:** constant `S_KM(h)` for all held-out patients at horizon h.
- **Evaluation:** same IPCW Brier function, same train-fold censoring KM, same held-out patients.

## Baseline B
- Not implemented. No leakage-safe simple clinical baseline justified with available documented endpoint semantics.

## Baseline C
- Null/intercept-only Cox not implemented (not needed; KM baseline serves as non-personalised reference).