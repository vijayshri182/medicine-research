# Phase 28 Executive Summary

Phase 28 audited Phases 24-27 without changing the frozen Phase 19.4 baseline. Reference CV deltas reproduced exactly. The Phase 27 OOB bootstrap had **no patient leakage** and correct model/KM multiplicity weighting, but used unweighted preprocessing and unweighted IPCW censoring KM. Weighted-IPCW correction was negligible; preprocessing-weight sensitivity was material relative to the tiny effect.

The CoxPH-vs-KM improvement remains **directionally negative (better) but not statistically defensible**: Phase 26 conditional OOF CI excluded zero, but Phase 27 refit OOB CI crossed zero (365d [-0.004172,0.000799], 730d [-0.009755,0.000927]). Influence analysis shows fragility.

Calibration is descriptive only; time-dependent AUC and sksurv library equivalence are blocked (sksurv not installed). Clinical endpoint is dataset-documented but not protocol-certified. Dataset is adequate for cautious internal exploration only, not reliable calibration/generalisation/clinical claims.

**Decision:** Pause model development. Prioritize endpoint/protocol recovery and external-cohort harmonization planning (Path B+D). No Kaggle submission. No model promotion.
