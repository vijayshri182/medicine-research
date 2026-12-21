# Phase 25 — Research Verdict

1. **CoxPH outperforms KM at 365 days?** **Yes, marginally (executed).** Delta Brier = -0.001582 (Cox better), 5/5 folds better. Difference is small.
2. **CoxPH outperforms KM at 730 days?** **Yes, marginally (executed).** Delta Brier = -0.004699, 4/5 folds better.
3. **Consistent across folds?** **Mostly.** 365d all folds; 730d 4/5. Fold variability exists.
4. **Calibration reasonably supported?** **Not established.** Descriptive pooled OOF bin check only; no slope/intercept/CI.
5. **Uncertainty intervals defensible?** **No rigorous CI.** Fold-level variability only.
6. **Time-dependent AUC validated?** **No (BLOCKED, no sksurv).**
7. **Survival probabilities numerically sound?** **Yes.** [0,1], no NaN/inf, monotonic across 365/730 (0 violations).
8. **Evidence of useful patient-level discrimination beyond population baseline?** **Weak/modest evidence.** Small but directionally consistent Brier improvement; prior C-index ~0.577. Not clinically validated.
9. **Clinically unresolved?** Endpoint progression criteria/death handling, external validity, Type 1 performance, calibration.
10. **Ready for further validation or return to endpoint/source recovery?** **Further validation possible but limited; endpoint/source recovery and calibration/AUC validation remain needed.** Keep Phase 19.4 frozen; no promotion, no Kaggle submission.