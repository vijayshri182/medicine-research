# Phase 17 — Study Type 1 / Domain-Shift Descriptive Audit

**Date:** 2026-12-21 (local)  
**Execution:** local only. No Kaggle. No submission. No new algorithms.

## Objective
Describe observable domain-shift signals between STUDYTYPE=2 training data and the visible mixed test set, without claiming type-1 validation.

## Data
- Train: 1146 patients, all STUDYTYPE=2; 606 events / 540 censored.
- Visible test: 6 patients (3 STUDYTYPE=1, 3 STUDYTYPE=2). No outcomes.
- Features: pruned challenger set (140) with proxies/unverified columns excluded.

## Findings (descriptive only)
- Missingness differences visible between type-1 and type-2 test patients for `MENOSTAT`, `STAGEINIT`, `STAGEINITDAY`, `STAGEBSL` (>=20 percentage point difference). With 3 patients per domain this is hypothesis-generating only.
- Training is exclusively STUDYTYPE=2; there are **no labelled type-1 outcomes**, so type-1 performance is not estimable/validated.
- The visible test sample is too small for reliable distribution modelling; hidden test size is larger but unavailable.
- A structurally different STUDYTYPE=1 domain could degrade rank quality even if type-2 CV is strong.

Machine-readable record: `artifacts/local/phase17/domain_shift_descriptive.json` (gitignored).

## Conclusion
Type-1 risk remains a material methodological limitation. The model is competition-ready only as a type-2-trained ranker applied to a mixed hidden set with unknown type-1 quality. Do not claim type-1 validation or leaderboard performance.

## Next
No further algorithm proliferation. Optional: sensitivity analysis of predictions under missingness/study-type perturbation, or stop at competition-ready local artifact pending Kaggle credential/authorization (not requested).
