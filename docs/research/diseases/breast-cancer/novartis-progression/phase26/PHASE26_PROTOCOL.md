# Phase 26 Protocol

## Objective
Independently assess whether frozen Phase 19.4 CoxPH improvement over training-fold KM baseline is statistically credible and robust.

## Preflight
- Branch main, HEAD d4725b3 at start. Phase 19.4 frozen (01fc2b8) unchanged. No Kaggle submission. No package installs.

## Reproduction
- Re-ran `scripts/run_phase25_calibration_uncertainty.py` and confirmed identical Phase 25 fold deltas.

## Uncertainty design (executed)
- **A. OOF paired patient bootstrap (executed):** resample 1146 OOF patients with replacement (500 replicates, seed=42), preserve patient-level pairing and fold membership; recompute IPCW Brier per fold using original train-fold censoring KM; aggregate weighted by fold n. Conditional on fixed OOF predictions (does NOT refit CoxPH/KM/censoring).
- **B. Full-pipeline patient bootstrap (NOT executed):** would require refit of preprocessing+CoxPH+KM+censoring per replicate with duplicate-patient leakage guard. Blocked by runtime/complexity in this pass; documented as proposed.

## Robustness (executed)
- Leave-one-fold-out delta summary.

## Not executed / blocked
- sksurv library comparison/time-dependent AUC (sksurv not installed).
- Full refit bootstrap.
- New calibration slope/intercept estimation.
