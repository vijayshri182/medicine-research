# Phase 22 Protocol — Feature Provenance, Leakage and Robustness Investigation

## Objective
Investigate why the Phase 21 all-engineered audit CoxPH representation (named 287 in Phase 21; actual current build 414 features) scored mean C-index 0.588928 (std 0.016062) vs frozen Phase 19.4 reference 0.577255 (std 0.024290, 140 features), and determine whether the gain is trustworthy.

## Safety / boundaries
- Phase 19.4 frozen (`01fc2b8`) unchanged. Phase 20A/20B/21 evidence unchanged.
- No Kaggle submission/upload. No paid compute. No patient-identifiable data committed.
- Unrelated untracked work preserved (`scripts/run_phase9_ablation.py`).

## Predeclared experiments (identical validation)
- Split: GroupKFold by `USUBJID`, n_splits=5, seed=42.
- Model: CoxPH (lifelines), penalizer=2.0, l1_ratio=0.0.
- Metric: Harrell C-index (type-2-only). Fold-level + aggregate + paired diff vs frozen.
- Preprocessing: fold-contained `prepare_fold` (category maps + median imputation fit on train fold only).

Experiments:
- A: Frozen 140 reference.
- B: Primary 403 representation (code-excluded unverified+missingness-risk proxies).
- C: All-engineered 414 audit representation (AUDIT-ONLY).
- D: Eligible baseline clinical/demographic.
- E: Eligible tumour/disease.
- F: Eligible treatment/history.
- G: Eligible lab/measurement longitudinal (Day 99 restricted).
- H: Eligible longitudinal/history excluding schedule/missingness indicators.
- I: Missingness-only diagnostic (not promotable).
- J: Visit/schedule-only diagnostic (not promotable).
- K: Administrative/provenance-only diagnostic (not promotable).
- L: Clean eligible combined (excludes AUDIT_ONLY/UNKNOWN/missingness/schedule/admin/identifier).
- S1-S4: sensitivity removals from audit (schedule, missingness, both, both+proxies+sparse uncertain blocks).

## Leakage/provenance checks
- Inventory every audit feature with source/group/temporal/missingness/schedule/identifier/eligibility.
- Confirm no USUBJID/labels in features; confirm fold-contained preprocessing; confirm Day-99 cutoff in engineered longitudinal code.
- Classify: ELIGIBLE / CONDITIONAL / AUDIT_ONLY / EXCLUDED / UNKNOWN.

## Decision rule
No promotion unless provenance documented, prediction-time availability established, leakage checks pass, reproducible patient-level validation, no admin/process-driven gain, stable folds, calibration/subgroup limitations documented, fair comparison vs Phase 19.4. Promotion recommendation != Kaggle submission authorization.
