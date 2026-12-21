# Phase 23 — Prediction Horizon Assessment

## Principle
Horizons were not chosen arbitrarily. Candidates were evaluated against observed event/censoring/risk-set support.

## Candidate horizons (Type 2 train, n=1146)
| Horizon | Events <= h | Censored <= h | At risk >= h | G(h) | Assessment |
|---:|---:|---:|---:|---:|---|
| 180d | 68 | 45 | 1033 | 0.959 | Weak for calibration/Brier (few events) |
| 365d | 196 | 95 | 856 | 0.910 | Potentially supportable for research metrics |
| 540d | 294 | 128 | 726 | 0.873 | Potentially supportable |
| 730d | 382 | 162 | 602 | 0.830 | Supportable for research metrics (best balance) |
| 1095d | 501 | 215 | 430 | 0.747 | Supportable but risk set shrinking; heavier IPCW reliance |

## Recommendation
- **Research-feasible horizons:** 365d, 730d (730d preferred for balance of events and risk set).
- **Not defensible as clinical decision horizons** without source endpoint/origin documentation.
- **Type 1:** no horizon can be validated.

## Blocked/unsupported claims
- No 1/3/5-year clinical horizon claim. 365/730/1095 are day-count candidates only.
- No external/generalizable horizon claim.
