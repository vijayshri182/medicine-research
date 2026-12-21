# Phase 26 — Phase 25 Reproduction

## Command
`python scripts/run_phase25_calibration_uncertainty.py`

## Result
**REPRODUCED (identical).**

| Horizon | CoxPH Brier | KM Brier | Delta (CoxPH-KM) | Cox better folds |
|---:|---:|---:|---:|---:|
| 365d | 0.1468254403239579 | 0.14840757972213658 | -0.0015821393981787113 | 5/5 |
| 730d | 0.22846684477370666 | 0.233166110307665 | -0.004699265533958397 | 4/5 |

Monotonicity violations: 0. Matches Phase 25 exactly.