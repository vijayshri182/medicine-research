# Phase 28 — Patient Influence and Feature Audit

## Patient influence (Phase 27, aggregate; no IDs)
| Horizon | Total delta | Top10 positive contrib sum | Top10 negative contrib sum |
|---:|---:|---:|---:|
| 365d | -0.001581 | +0.000567 | -0.000845 |
| 730d | -0.004699 | +0.001190 | -0.001319 |

Small total effect is comparable to top influential-patient contributions. Gain is **fragile**; not attributed to a single reported ID.

## Feature trustworthiness (Phase 22 carried forward)
- 414-audit gain explained by audit-only/proxy/sparse uncertain features; clean eligible set returns to baseline.
- Frozen 140-feature set remains the only defensible retained set.

## Verdict
**PARTIALLY_VALIDATED / concerning fragility.** No patient removal, no model change.
