# Phase 28 — Dataset Adequacy

## Observed (verified from prior audited phases)
- n=1146 Type 2 training rows (one per patient), 606 events, 540 censored.
- Event rate ~52.9%. Median follow-up ~772.5 days; max ~2515 days.
- 6-row Kaggle test (3 Type 1, 3 Type 2), unlabeled.
- 140 frozen features.

## Assessment
1. **Internal exploratory research:** Adequate with caveats (606 events supports modest penalized Cox).
2. **Reliable calibration:** Marginal/insufficient for strong claims.
3. **Subgroup performance:** Insufficient.
4. **Model selection:** Limited; tuning risks optimism.
5. **External generalisation claims:** No.
6. **Desirable additions:** Primary protocol/data dictionary; compatible external cohort with documented progression endpoint; more events per horizon/subgroup; labeled Type 1. No precise sample-size number claimed without pre-specified target effect/precision calculation.

## Verdict
Adequate for cautious internal exploratory modeling; inadequate for clinical/calibration/generalisation claims.
