# Phase 28 — Bootstrap Implementation Audit

## Audited artifact
`scripts/run_phase27_full_pipeline_bootstrap.py` (commit `0b9beae`).

## A1 Sampling / leakage (EXECUTED)
- Sampling unit: row indices of 1146-row training frame (one row per patient/USUBJID). 
- Multiplicity: `np.unique(samp, return_counts=True)` -> weights. Weight sum equals n.
- OOB mask excludes all in-bag unique indices; assert no overlap. **No leakage by construction.**
- Duplicates collapse into in-bag unique + frequency weight; cannot appear in OOB.

## A2 Weighted vs unweighted preprocessing (EXECUTED)
- Phase 27 fits preprocessing (`prepare_fold`: category maps, median imputation, low-variance drop) on unique in-bag rows **without weights**.
- CoxPH/KM fit use weights. IPCW censoring KM in Phase 27 used **unweighted** unique in-bag rows.
- Sensitivity (20 paired replicates, weighted-prep proxy via duplicated in-bag rows): mean abs delta diff 0.000366 (365d) / 0.000735 (730d), max 0.00104/0.00166. Means stayed negative but difference is material relative to effect size (~0.0016/0.0047).

## A3 CoxPH weighted fitting (PARTIALLY_VALIDATED)
- lifelines 0.30.3 `CoxPHFitter.fit` supports `weights_col`. Synthetic check: weighted fit log-partial-hazards matched duplicated-row fit (max abs diff 0.0 in tested case).

## A4 KM / censoring KM weights (EXECUTED)
- lifelines KM supports `weights`. Synthetic: weighted KM equals duplicated-row KM (max abs diff <1e-10).
- IPCW uses G(T_i-) for events and G(h) for at-risk (code-verified). Weighted censoring KM added in Phase 28 (`train_weights`) matches duplicated-row KM.

## A5 OOB support / selection (EXECUTED)
- 200/200 replicates succeeded, 0 failed. No failed-replicate bias observed.

## A6 Verdict
**PARTIALLY_DEFENSIBLE** for the stated OOB resampling estimand.
- No original-patient leakage (good).
- Model/KM weighting correct; Cox weight semantics synthetically consistent.
- Preprocessing unweighted (material sensitivity relative to effect size).
- Original IPCW censoring KM unweighted (negligible impact; mean abs diff ~8e-6/2.2e-5).
- Estimand is OOB bootstrap, not 5-fold CV nested bootstrap.

Corrected IPCW weighting option implemented (backward compatible); Phase 27 results preserved.
