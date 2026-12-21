# Phase 23 — Validation Design Review

## Reviewed components
- `src/novartis_bc/pipeline.py` (splits, preprocessing, Cox CV, frozen runner)
- `src/novartis_bc/validation/metrics.py` (C-index)
- `scripts/run_phase21_research.py`, `scripts/run_phase22_feature_audit.py`

## Findings
- **Patient-level isolation:** PASS. `get_cv_splits()` uses `GroupKFold` with `groups=train[USUBJID]`.
- **Determinism:** PASS for splits/config (`n_splits=5`, `seed=42` recorded; GroupKFold deterministic given groups/order).
- **Fold-contained preprocessing:** PASS. `prepare_fold()` fits category maps and median imputer on train fold only, applies to valid fold.
- **Label leakage:** PASS. PROGRESS/PROGRESSDAY excluded from feature matrices.
- **C-index definition:** Harrell-style concordance; risk direction higher = higher risk (`predict_partial_hazard`). Consistent across phases.
- **Ties:** handled by 0.5 tie credit in metric (as implemented); acceptable but should be documented.
- **Frozen baseline immutability:** PASS. Phase 19.4 frozen runner unchanged.
- **Censoring-aware metrics:** previously absent; Phase 23 adds IPCW Brier utility (not yet integrated into full pipeline report).

## Limits
- 5 CV folds are internal only; not independent external studies.
- Small test set (n=6 unlabeled) gives no meaningful holdout validation.
- Type 1 not validated.
- No nested tuning protocol for new models beyond predeclared candidates.
