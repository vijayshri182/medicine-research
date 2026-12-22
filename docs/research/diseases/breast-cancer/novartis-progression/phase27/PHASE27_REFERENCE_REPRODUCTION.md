# Phase 27 — Reference Reproduction

## Status: REPRODUCED

Phase 25/26 reference (5-fold GroupKFold, seed 42, frozen CoxPH 140/penalizer=2.0/l1=0.0, train-fold KM baseline, train-fold censoring KM, IPCW G(T_i-)):

| Horizon | Delta Brier (CoxPH-KM) |
|---:|---:|
| 365d | -0.0015821393981787113 |
| 730d | -0.004699265533958397 |

Matches Phase 26 exactly.