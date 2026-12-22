# Phase 27 — Research Verdict

1. **Phase 25/26 results reproduced?** **YES (REPRODUCED).**
2. **Valid full-pipeline uncertainty method implemented?** **PARTIALLY_VALIDATED.** OOB patient bootstrap with refit/weights/no overlap executed (200 reps). Not identical to 5-fold CV estimand; preprocessing unweighted.
3. **Bootstrap replicates succeeded?** **200/200 (0 failed).**
4. **CoxPH improvement persists at 365d?** **Directionally yes, not statistically defensible.** Mean delta -0.001719 but 95% CI [-0.004172, 0.000799] crosses zero (P(delta<0)=0.92).
5. **Persists at 730d?** **Directionally yes, not statistically defensible.** Mean delta -0.004818 but 95% CI [-0.009755, 0.000927] crosses zero (P(delta<0)=0.95).
6. **Intervals defensible for stated estimand?** **Partially.** Defensible for OOB resampling estimand; not a full 5-fold CV refit-bootstrap CI.
7. **Censoring-aware calibration supported?** **No (descriptive only).**
8. **IPCW Brier independently validated?** **PARTIALLY_VALIDATED** (manual/synthetic). Library equivalence BLOCKED.
9. **Time-dependent AUC validated?** **BLOCKED.**
10. **Patient influence reveals concentration of gain?** **Yes, fragility.** Small total effect comparable to top influential contributions.
11. **Improvement survives robustness analysis?** **Partially.** Direction stable on average/LOFO; CI crosses zero; influence-fragile.
12. **Clinically unresolved?** Endpoint criteria/death handling, calibration, external validity, Type 1, clinical utility.
13. **Evidence sufficient for stronger claim?** **No.** Preliminary directional evidence only. Phase 19.4 remains frozen; no promotion; no Kaggle submission.