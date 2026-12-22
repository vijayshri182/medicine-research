# Phase 29 — Sample Size and Data Requirements

## What can be stated defensibly
- Current data: 1146 patients, 606 events, 540 censored (Type 2 only). Adequate for cautious internal exploratory modeling; not for reliable calibration/generalisation/clinical claims.
- External validation requires outcome-compatible cohort(s) with sufficient events at target horizons and known censoring/time origin.
- Riley et al. (prognosis model validation guidance) style principles (conceptual): precision depends on event count, outcome proportion, calibration/ discrimination targets, and censoring — not a single EPV threshold. **No numeric Riley calculation executed here**; no invented minimum N.

## Requirements by purpose
| Purpose | Minimum evidence needed |
|---|---|
| Model development refinement | Not recommended now (endpoint/uncertainty blockers). |
| Internal validation | Existing CV + OOB/bootstrap evidence exists; still limited. |
| External validation | >=1 cohort with compatible endpoint/time origin/censoring; adequate events per horizon; prespecified protocol. |
| Subgroup assessment | Larger event counts per subgroup; currently insufficient. |

## Recommendation
Prioritize **endpoint-compatible data/protocol** over raw sample count. A larger but endpoint-mismatched cohort would be misleading.
