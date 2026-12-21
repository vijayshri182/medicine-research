# Phase 26 — Research Verdict

1. **Phase 25 results reproduced?** **YES (REPRODUCED).** Identical fold deltas.
2. **CoxPH improvement persists under paired uncertainty at 365d?** **PARTIALLY_VALIDATED.** Conditional OOF paired bootstrap (500 reps): delta -0.001582, 95% CI [-0.002738, -0.000483], P(delta<0)=0.996. Conditional on fixed predictions (no refit).
3. **Persists at 730d?** **PARTIALLY_VALIDATED.** Delta -0.004699, 95% CI [-0.007457, -0.002233], P(delta<0)=1.000. Conditional.
4. **Confidence intervals defensible?** **Only as conditional/fixed-prediction bootstrap CIs.** Not full-procedure CIs.
5. **Full-pipeline bootstrap adds meaningful evidence?** **BLOCKED/NOT EXECUTED.** Proposed.
6. **IPCW Brier independently validated?** **PARTIALLY_VALIDATED** (manual/synthetic). Library equivalence BLOCKED (no sksurv).
7. **Time-dependent AUC validated?** **BLOCKED.**
8. **Calibration supported?** **No (descriptive only).**
9. **Improvement survives reasonable robustness checks?** **Yes for leave-one-fold-out direction (EXECUTED).** Limited scope.
10. **Credible evidence of patient-level predictive value beyond KM?** **Weak-to-moderate preliminary evidence.** Small but directionally consistent Brier improvement and conditional bootstrap CI excludes zero; but effect small, no refit-bootstrap, no external validation, calibration unresolved.
11. **Clinically unresolved?** Endpoint progression criteria/death handling, censoring reasons, external validity, Type 1, calibration, clinical utility.
12. **Ready for stronger research claim or preliminary?** **Preliminary only.** Phase 19.4 remains frozen; no promotion; no Kaggle submission.