# Phase 28 — Research Verdict

1. **Phase 27 OOB bootstrap statistically defensible?** **PARTIALLY_DEFENSIBLE.** No leakage; model/KM weights correct; preprocessing unweighted (material sensitivity); original IPCW censoring KM unweighted (negligible). OOB estimand != CV nested bootstrap.
2. **Multiplicity weights handled correctly?** **PARTIALLY_VALIDATED.** KM/Cox weight equivalence synthetically validated; IPCW now supports weights; preprocessing not weighted.
3. **Unweighted preprocessing materially affects bootstrap estimand?** **YES, potentially material** relative to tiny effect (mean abs diff ~0.00037/0.00073; max ~0.0010/0.0017).
4. **Full-pipeline uncertainty evidence sufficient?** **No.** OOB CI crosses zero; nested CV bootstrap not run.
5. **Repeated patient-level CV adds useful evidence?** **No.** GroupKFold deterministic/non-informative.
6. **CoxPH improvement over KM robust?** **No / directionally promising but uncertain.** Conditional CI excluded zero; refit OOB CI crossed zero; influence-fragile.
7. **IPCW Brier independently validated?** **PARTIALLY_VALIDATED** (manual/synthetic). Library equivalence **BLOCKED**.
8. **Time-dependent AUC validated?** **BLOCKED.**
9. **Calibration established?** **No (descriptive only).**
10. **Patient influence findings concerning?** **Yes.**
11. **Current dataset adequate for internal research?** **Marginally yes (exploratory).**
12. **Adequate for reliable calibration?** **No.**
13. **External validation feasible?** **Potentially, but BLOCKED/unexecuted.**
14. **Original clinical endpoint verified?** **No (dataset-documented only).**
15. **Additional data necessary?** Primary protocol/data dictionary; compatible external cohort with documented progression endpoint/covariate overlap; labeled Type 1.
16. **Continue/change direction/pause model development?** **Pause model development; pursue endpoint/data acquisition (Path B+D).**
17. **Next scientifically justified phase?** Protocol/endpoint recovery + external cohort harmonization spec; optional sksurv metric validation if approved.

Labels: EXECUTED, REPRODUCED, PARTIALLY_VALIDATED, BLOCKED, UNRESOLVED, PROPOSED.
