# Phase 23 — Feature Version Reconciliation

## Question
Why did Phase 21 report 276/287-feature representations while Phase 22 reported 403/414?

## Evidence (inspected)
- Phase 21 script at commit `7492c19` (`scripts/run_phase21_research.py`) names candidates `cox_primary_276_representation` (rep `primary_276`) and `cox_all_engineered_287_audit_representation` (rep `all_engineered_audit_287`).
- Phase 21 actual executed results (local artifact `artifacts/local/phase21/phase21_results.json`, executed 2026-12-21) record:
  - `cox_frozen_phase19_4_reference` n_features=140
  - `cox_primary_276_representation` n_features=403
  - `cox_all_engineered_287_audit_representation` n_features=414
- Phase 22 actual executed results (local artifact `artifacts/local/phase22/phase22_results.json`) record:
  - `A_frozen_140_reference` n=140
  - `B_primary_403_representation` n=403
  - `C_all_engineered_414_audit` n=414
- CV values match for equivalent actual matrices:
  - Primary 403: mean 0.5643758582644048, std 0.013833760457775162 in both Phase 21 and Phase 22.
  - Audit 414: mean 0.5889281186258035, std 0.016062454239100254 in both Phase 21 and Phase 22.
  - Frozen 140: 0.5772549857852112 in both.

## Root cause
**Documentation/naming label error in Phase 21 script/report**, not a matrix difference. The Phase 21 candidate names/strings said “276/287” but the code built features via `build_feature_frames()` with the same current code/config and the actual executed matrices had 403/414 columns. Phase 22 used the same builder/config and obtained identical actual counts and identical CV results.

## What did not change
- Frozen 140-feature reference: unchanged (same 140 list, same CV).
- Feature builder code path: `PipelineConfig(mode="final", prune_uncertain_categories=False, include_excluded_for_audit=True/False)` in both phases.
- Data root: same local `novartis-breastcancer/` files.

## Why 403/414 (actual) vs earlier historical 276/287 names
The 276/287 numbers appear to be stale labels carried into Phase 21 naming (likely from an earlier mental/model count) and were not validated against the actual built matrix size. The authoritative evidence is the executed `n_features` recorded in results. Earlier Phase 10-15 docs may reference 276/287 in historical context; those historical phase artifacts were produced by earlier code states and are not rewritten here.

## Comparability statement
- Phase 21 and Phase 22 executed **equivalent actual matrices** for primary (403) and audit (414) representations. Comparisons between Phase 21 and Phase 22 for these representations are **comparable**.
- Any historical reference to “287/276” in Phase 21 text should be read as “414/403 actual build count (naming error)”. Limited comparability applies only to the label, not to the executed matrices.
- No historical results rewritten.
