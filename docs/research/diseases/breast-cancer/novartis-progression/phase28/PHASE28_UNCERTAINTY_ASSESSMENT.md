# Phase 28 — Uncertainty Assessment

## Estimands (distinct)
1. **Fixed OOF prediction bootstrap (Phase 26):** resamples OOF patients; fixed predictions. Captures evaluation/patient-sampling uncertainty conditional on fitted models; does NOT capture refit variability.
2. **OOB training+evaluation bootstrap (Phase 27):** refits CoxPH/KM/censoring on weighted in-bag; evaluates OOB. Captures resampling+refit variability for OOB estimand; NOT identical to 5-fold CV estimand; preprocessing unweighted.
3. **Repeated patient-level CV:** GroupKFold deterministic (non-informative with seed changes).
4. **Full nested patient-level bootstrap:** not executed (complexity/runtime).
5. **External validation uncertainty:** not estimable.

## Results
| Source | 365d delta | 95% interval | Crosses 0 |
|---|---:|---:|---:|
| Phase 25 CV point | -0.001582 | n/a | n/a |
| Phase 26 OOF paired bootstrap (500) | -0.001587 mean | [-0.002738,-0.000483] | No (conditional) |
| Phase 27 OOB full-pipeline (200) | -0.001719 mean | [-0.004172,0.000799] | **Yes** |
| Phase 28 weighted-IPCW pilot (30) | -0.001696 mean | pilot | n/a |

730d same pattern: Phase 26 conditional CI excludes zero; Phase 27 OOB CI crosses zero.

## Conclusion
**Directionally promising but uncertain / not statistically defensible as full-procedure improvement.** The only refit-variability interval (Phase 27 OOB) crosses zero.
