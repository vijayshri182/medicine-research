# Phase 27 Protocol

## Objective
Full-pipeline uncertainty, calibration status, independent metric validation, and influence/robustness for frozen Phase 19.4 CoxPH vs training-fold KM baseline.

## Safety
- Phase 19.4 frozen (`01fc2b8`) unchanged. Phases 24-26 preserved. No Kaggle submission. No paid compute. No package installs.

## Reproduction
- Phase 25/26 reference deltas reproduced: 365d -0.0015821393981787113, 730d -0.004699265533958397.

## Methods executed
- Full-pipeline OOB patient bootstrap (200 replicates, seed=42): resample 1146 IDs with replacement; unique in-bag with weights for CoxPH/KM/censoring; OOB held-out evaluation; no original-patient overlap. Preprocessing fit on in-bag (unweighted limitation).
- Patient influence analysis (OOF paired Brier contribution deltas).
- IPCW manual/synthetic validation status carried forward.

## Not executed / blocked
- sksurv library equivalence and time-dependent AUC (not installed).
- Refit bootstrap with fold-contained CV inside each replicate (complex; OOB design used instead).
- Censoring-aware calibration slope/intercept with valid CIs.
- Package installs.