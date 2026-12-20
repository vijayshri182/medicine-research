# Phase 11 — Primary Validated Baseline (Proxies Excluded)

**Date:** 2026-12-21 (local)  
**Execution:** local only. No Kaggle. No leaderboard submission. No new algorithms.

## Objective
Establish and record the **primary validated baseline** after Phase 10 proxy exclusions, using the same grouped-CV/Cox configuration and proving reproducibility.

## Methods
- Data: `novartis-breastcancer/train.csv` (1146 patients, 606 events, 540 censored, STUDYTYPE=2 only).
- Feature set: primary validated pipeline default; `EXCLUDED_FROM_PRIMARY` enforced (unverified post-baseline count columns + Phase 10 missingness-risk/provenance-uncertain proxies: HISTGRAD, RECSTATUS1-3, META, METALOC1-6). Guard asserted at runtime.
- n_features_input=276; per-fold post-variance-filter varies.
- CV: GroupKFold by `USUBJID`, n_splits=5, seed=42 (recorded; GroupKFold deterministic).
- Model: CoxPHFitter(penalizer=2.0, l1_ratio=0.0), fold-contained category maps + median imputation.
- Metric: Harrell C-index, **type-2-only**. Type-1 not validated.

## Results (real, reproducible)
Run 1 = Run 2 (identical fold scores):
- Mean C-index: **0.547869**
- Std: **0.017770**
- Fold scores: `[0.564237, 0.574037, 0.533805, 0.530238, 0.537026]`
- Fold event counts: 125, 117, 128, 112, 124 (events); censored 105, 112, 101, 117, 105.

Machine-readable record: `artifacts/local/phase11/primary_baseline_results.json` (gitignored).

## Comparison with audit-mode baseline
- Audit-mode baseline including proxies: mean 0.580281, std 0.008699 (287 input features) — not primary validated.
- Primary validated baseline excluding proxies: mean 0.547869, std 0.017770 (276 input features).
- Difference: -0.032412 in mean CV; this is consistent with Phase 10 "baseline without proxies" audit result and is **not** evidence that proxies are clinically valid. Phase 10 found proxy missingness/provenance risk; they remain excluded.

## Limitations
- Type-2-only; no type-1 validation; no external validation.
- Small fold count (5) and single dataset; differences near fold std are not reliable.
- No causal claims.

## Next
Investigate Day-99-safe clinical signal that does not rely on excluded proxies. Candidate: longitudinal deterioration/trajectory features (already Day-99 filtered) vs this primary baseline using identical folds and paired differences. Keep type-2-only labeling. No Kaggle/submission.
