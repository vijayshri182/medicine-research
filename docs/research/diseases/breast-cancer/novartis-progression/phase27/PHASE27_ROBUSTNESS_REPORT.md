# Phase 27 — Robustness Report

## Executed
- Phase 26 leave-one-fold-out: direction remained negative at both horizons.
- Full-pipeline OOB bootstrap: direction negative on average but 95% CI crosses zero (365d and 730d).
- Patient influence: small effect, sensitive to influential observations.

## Not executed
- Alternative censoring boundary conventions (would change estimand).
- Repeated-CV grid (avoided to prevent selection).

## Conclusion
Directional robustness is limited: mean effect favors CoxPH, but full-pipeline uncertainty crosses zero and influence analysis shows fragility.