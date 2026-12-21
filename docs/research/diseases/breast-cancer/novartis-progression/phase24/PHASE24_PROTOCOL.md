# Phase 24 Protocol

## Objective
Recover endpoint source meaning, validate IPCW Brier math, and execute censoring-aware fold evaluation for frozen Phase 19.4.

## Safety
- Phase 19.4 frozen (`01fc2b8`) unchanged. No Kaggle submission. No paid compute. No patient data in Git.

## Executed
- Source recovery from Kaggle dataset page (public docs).
- IPCW implementation reviewed/fixed to use G(T_i-) for event weights; synthetic reference tests added.
- Fold evaluation script executed for frozen CoxPH at 365/730 days (real local data).
- Docs/manifests created.

## Blocked
- scikit-survival reference comparison (not installed).
- Time-dependent AUC.
- Full clinical protocol certification.
- External validation.