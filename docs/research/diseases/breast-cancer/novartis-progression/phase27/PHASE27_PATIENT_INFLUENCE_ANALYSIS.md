# Phase 27 — Patient Influence Analysis

## Method (executed)
OOF paired per-patient IPCW Brier contribution differences (CoxPH contribution minus KM contribution), using fold-specific train censoring KM. Aggregate reported only (no patient IDs).

## Results
| Horizon | n | n included | Total delta (mean contrib) | Top10 positive delta sum | Top10 negative delta sum |
|---:|---:|---:|---:|---:|---:|
| 365d | 1146 | 1051 | -0.001581 | +0.000567 | -0.000845 |
| 730d | 1146 | 984 | -0.004699 | +0.001190 | -0.001319 |

## Interpretation
- Effect is small overall; top influential patients (both directions) have contributions comparable to total effect magnitude.
- This indicates the small gain is fragile to influential observations, though not driven by a single ID.
- Primary analysis unchanged. No patients removed.