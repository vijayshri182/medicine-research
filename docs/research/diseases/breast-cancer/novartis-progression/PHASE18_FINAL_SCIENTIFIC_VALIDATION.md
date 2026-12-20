# Phase 18 — Final Scientific Validation & Release Readiness

**Date:** 2026-12-21 (local)  
**Branch/commit base:** `main` / `94d4015` (audited)  
**Execution:** local only. No Kaggle. No leaderboard submission. No new algorithms. No patient-level data committed.

## 1. Frozen candidate definition

**Model:** CoxPHFitter (lifelines), `penalizer=2.0`, `l1_ratio=0.0`  
**CV:** GroupKFold by `USUBJID`, n_splits=5, seed=42 (recorded; GroupKFold deterministic)  
**Metric:** Harrell C-index, **type-2-only** (training labels are STUDYTYPE=2 only)  
**Risk direction:** higher prediction = higher progression risk (`predict_partial_hazard`)  
**Feature variant:** `final` (Day-99 engineered) + `prune_uncertain_categories=True`  
**Feature count:** 140  
**Feature list (authoritative):** `docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json`  
**Excluded (enforced):** `EXCLUDED_FROM_PRIMARY` (16 cols: unverified post-baseline counts + HISTGRAD/RECSTATUS1-3/META/METALOC1-6)  
**Pruned prefixes (enforced):** `SAEHLG_`, `SAESOC_`, `CTCHLG_`, `CTCSOC_`, `MHHLG_`, `MHSOC_`, `CMATC_`  
**Runner:** `scripts/run_pruned_challenger.py` (uses shared `src/novartis_bc/pipeline.py`)  
**Artifacts (gitignored):** `artifacts/local/phase15/pruned_validation_results.json`, `artifacts/local/pruned_challenger/experiment_pruned-challenger-*.json`

## 2. Independent reproduction evidence (real, local)

Independent re-run (Phase 18) reproduced the frozen candidate exactly:
- n_features: 140
- fold scores: `[0.564749, 0.610803, 0.562207, 0.547578, 0.600939]`
- mean: `0.577255`, std: `0.024290`

Matches prior artifacts:
- Phase 15: same folds/mean/std (reproduced twice in artifact).
- Phase 16 runner: same folds/mean/std, local submission validated.

Guards verified by code+tests:
- no excluded/proxy features present
- no pruned-category prefixes present
- patient-level GroupKFold (USUBJID) used
- fold-contained preprocessing (category maps + median imputer fit inside fold)
- Day-99 cutoff enforced in feature engineering
- survival targets `PROGRESSDAY`/`PROGRESS` used; censored patients retained by Cox

## 3. Model-selection bias assessment

**Risk:** real. The 140-feature challenger was selected after multiple experiments on the same validation framework (feature ablations, pruning, penalizer checks). Reported CV may be optimistically biased.

**Nested/held-out assessment (performed, limited):**
- Outer GroupKFold 5 folds; inner GroupKFold 4 folds on outer-train.
- Inner loop selected among 3 pre-specified candidates only: `primary_276`, `all_engineered_403`, `pruned_140` (fixed configs, penalizer=2.0).
- Result: inner CV selected `pruned_140` in **5/5 outer folds**.
- Outer scores (same frozen evaluation): primary 0.547869±0.017770; all_engineered 0.564376±0.013834; pruned 0.577255±0.024290. Nested-selected mean 0.577255.

**What this does NOT prove:** it does not remove selection bias from the earlier pruning decision itself (pruning rule was designed after seeing full-data CV patterns). A fully unbiased estimate would require re-running the full research/feature-pruning process inside each outer fold; not performed (would require redesigning the research program, not just re-fitting).

**Conclusion:** candidate is robust among the pre-specified finalists and reproducible; reported mean C-index may still be inflated by research-era selection bias. Treat as internally validated candidate, not independent/external validation.

## 4. Baseline vs challenger comparison (identical folds)

| Model | n features | Mean | Std | Fold scores | Paired diff vs primary |
|---|---:|---:|---:|---|---:|
| Primary validated baseline | 276 | 0.547869 | 0.017770 | [0.564237,0.574037,0.533805,0.530238,0.537026] | 0.000000 |
| Pruned challenger | 140 | 0.577255 | 0.024290 | [0.564749,0.610803,0.562207,0.547578,0.600939] | +0.029386 (better 5/5 folds) |

Paired per-fold diffs (challenger-primary): `[+0.000512, +0.036766, +0.028402, +0.017340, +0.063912]`.

Uncertainty: 5 folds on 1146 patients (606 events). Differences are encouraging but not definitive; fold std is non-trivial.

## 5. Temporal leakage and preprocessing audit

- Day-99 cutoff enforced in feature engineering/aggregation for longitudinal/prior-history features.
- Proxies with missingness/provenance/temporal uncertainty excluded from primary/challenger (`HISTGRAD`, `RECSTATUS1-3`, `META`, `METALOC1-6`).
- Unverified post-baseline count columns excluded (`SAECOUNT, CTCCOUNT, AEACNRIB, MHCOUNT, CMCOUNT`).
- Sparse AE/CTC/MH/CM category blocks pruned from challenger due to provenance/timing uncertainty and noise.
- Fold-contained preprocessing: category maps and median imputer fit on training fold only.
- No target columns in features. No submission rows from training data.

Residual risk: baseline-table columns without explicit day fields cannot be independently proven Day-99-safe from package alone (documented in Phase 10).

## 6. Study-type domain-shift limitations

- Training: all STUDYTYPE=2 (1146 rows). No labelled STUDYTYPE=1 outcomes.
- Visible test: 3 type-1 + 3 type-2 rows (no outcomes). Hidden test is mixed/larger but unavailable.
- Descriptive audit found missingness differences for `MENOSTAT`, `STAGEINIT`, `STAGEINITDAY`, `STAGEBSL` between visible type-1/type-2 (n=3 per domain; hypothesis-generating only).
- **Cannot be validated:** type-1 predictive performance, calibration, or rank quality. Unsupervised distribution checks do not establish generalisation.

## 7. Submission-readiness results (local)

Runner: `python scripts/run_pruned_challenger.py` (real local execution)
- Loaded actual `novartis-breastcancer/test.csv` dynamically (no hardcoded IDs).
- Output: `artifacts/local/pruned_challenger/submission_pruned_challenger.csv` (gitignored, local artifact only).
- Validation: 6 rows, columns exactly `USUBJID,prediction`, IDs match test order exactly, no duplicates, no missing/infinite predictions.
- `type2_only=True`, `type1_validated=False`, `leaderboard_submitted=False`.

Not submitted to Kaggle.

## 8. Remaining risks and recommended next action

- Model-selection bias not fully eliminated (pruning decision made on observed CV).
- Type-1 performance unknown.
- No external validation.
- Small-dataset uncertainty (5 folds).
- Some baseline fields lack independent Day-99 provenance proof.

Recommended next action (external gate): only with explicit user approval and configured credentials, run Kaggle environment verification/execution; **do not submit** without explicit approval. No further local model proliferation justified.

## 9. Final classification

**Classification: Internally validated candidate / competition-ready candidate (local artifact only).**

Not externally validated. Not competition-validated by leaderboard. Type-1 performance not validated. No submission performed.
