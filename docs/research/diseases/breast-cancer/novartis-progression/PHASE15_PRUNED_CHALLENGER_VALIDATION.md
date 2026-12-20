# Phase 15 — Pruned Challenger Validation

**Date:** 2026-12-21 (local)  
**Execution:** local only. No Kaggle. No submission. No new algorithms.

## Objective
Validate reproducibility and penalizer sensitivity of the Phase 14 pruned challenger before promotion.

## Methods
- Primary baseline (276) vs pruned challenger (140: primary + Day-99 engineered minus AE/CTC/MH/CM category blocks).
- Proxies/unverified features excluded (guard asserted).
- GroupKFold by USUBJID, n_splits=5, seed=42; CoxPHFitter penalizers {1,2,5,10}; fold-contained preprocessing.
- Harrell C-index, **type-2-only**. n=1146, events=606, censored=540.

## Results (real, local)
- Pruned challenger run 1 = run 2 (identical): mean **0.577255**, std **0.024290**, folds `[0.564749,0.610803,0.562207,0.547578,0.600939]`.
- Primary baseline: mean 0.547869, std 0.017770.
- Paired diff vs primary: **+0.029386** (better on 5/5 folds).
- Penalizer sensitivity (pruned): 1 -> 0.583374, 2 -> 0.577255, 5 -> 0.567260, 10 -> 0.561414 (std ~0.024–0.025). Direction: lower penalizer better, but all settings beat primary baseline (0.544–0.553 range in Phase 13).

Machine-readable record: `artifacts/local/phase15/pruned_validation_results.json` (gitignored).

## Decision
Promote the pruned challenger as **current best reproducible type-2-only result** within this project. Keep it challenger/primary distinction:
- Primary validated baseline remains 0.547869 (276 features) because it is the simplest proxy-free pipeline.
- Best reproducible challenger: 0.577255 ± 0.024290 (140 features), pruned, same grouped CV; better across penalizers and reproducible.
- Do not claim type-1 validation, external validation, or causal validity. No Kaggle/submission.

## Limitations
- Single dataset, 5 folds; +0.0294 mean gain is near but exceeds fold std; promising but not definitive.
- Sparse category provenance risk remains for excluded blocks; pruned set reduces reliance on them.
- No type-1 labels; hidden test mixed STUDYTYPE.

## Next
Build a competition-ready pipeline wrapper for the pruned challenger (no submission), validate submission format locally, update MASTER_WBS/docs/tests, and commit/push. Kaggle execution only with explicit credentials/authorization.
