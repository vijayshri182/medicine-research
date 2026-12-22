# Phase 27 — Bootstrap Results

## Full-pipeline OOB bootstrap (200 replicates, seed=42, 180s)

| Horizon | CV point delta | Boot mean delta | Boot std | 95% percentile CI | P(delta<0) | Success |
|---:|---:|---:|---:|---:|---:|---:|
| 365d | -0.001582 | -0.001719 | 0.001253 | [-0.004172, 0.000799] | 0.92 | 200/200 |
| 730d | -0.004699 | -0.004818 | 0.002844 | [-0.009755, 0.000927] | 0.95 | 200/200 |

## Interpretation
- Point estimates remain negative (favor CoxPH).
- **95% CIs cross zero** for both horizons under this full-pipeline OOB design.
- This is more conservative than Phase 26 conditional OOF bootstrap (which excluded zero but did not refit models).
- Evidence is **preliminary/directional**, not a defensible claim of statistically significant full-procedure improvement.

## Status
EXECUTED. Full-pipeline uncertainty estimate obtained for OOB estimand.