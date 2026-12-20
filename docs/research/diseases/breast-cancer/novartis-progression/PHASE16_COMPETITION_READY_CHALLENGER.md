# Phase 16 — Competition-Ready Pruned Challenger (Local Artifact Only)

**Date:** 2026-12-21 (local)  
**Execution:** local only. No Kaggle. No leaderboard submission. No new algorithms.

## Objective
Package the Phase 15 pruned challenger as a reproducible local runner that produces a validated submission-format artifact, without any external submission.

## Implementation
- `src/novartis_bc/pipeline.py`: added `PRUNED_CATEGORY_PREFIXES`, `prune_uncertain_category_features()`, and `PipelineConfig.prune_uncertain_categories`.
- `scripts/run_pruned_challenger.py`: uses `mode='final'`, prunes uncertain categories, asserts no excluded/proxied/pruned features, runs grouped CV, fits full Cox model, writes `artifacts/local/pruned_challenger/submission_pruned_challenger.csv`, validates submission IDs/finite values, records experiment JSON.
- Test: `tests/test_pruned_challenger_runner.py`.

## Real local execution
- Config: CoxPHFitter(penalizer=2.0,l1_ratio=0.0), GroupKFold by USUBJID, n_splits=5, seed=42.
- n_features=140, excluded_features_count=16, pruned prefixes applied.
- CV mean **0.577255**, std **0.024290**, folds `[0.564749,0.610803,0.562207,0.547578,0.600939]` (identical to Phase 15 artifact).
- Submission artifact validated: 6 rows, finite predictions, IDs match visible test order.
- `leaderboard_submitted=False`, `type1_validated=False`.

Machine-readable record: `artifacts/local/pruned_challenger/experiment_pruned-challenger-*.json` (gitignored).

## Boundaries
This is a local competition-format artifact only. No Kaggle execution, no leaderboard submission, no type-1 validation claim. Patient-level/derived data remain gitignored.

## Status
Competition-ready local challenger established. Next: update master roadmap/baseline references and commit/push.
