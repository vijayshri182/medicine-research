# Phase 29 — Day-99 Landmark Assessment

## Documented (VERIFIED_FROM_DATASET_DOCUMENTATION)
- All train/test patients belong to Day-99 landmark risk set (`PROGRESSDAY > 99`).
- Every patient remained under observation past Day 99.
- All features stop at Day 99; all feature `*DAY` values are `<= 99`.
- Time origin is treatment start (Baseline, Day 0).

## Interpretation (INFERRED/PROJECT_CONVENTION_ONLY)
- The prediction task is conditional on surviving/remaining under observation without recorded progression past Day 99 (landmark cohort).
- This reduces immortal-time bias from using post-baseline features, because features are restricted to <=99 and cohort is conditioned on PROGRESSDAY>99.
- However, it introduces **selection/transportability** limits: model applies to Day-99 survivors/at-risk patients, not all treatment starters.

## Unresolved
- Whether original study defined this as a formal landmark analysis.
- Exact eligibility rule around progression assessment timing at/near Day 99.
- Whether censoring before Day 99 occurred in source data (excluded from this cohort by construction).
