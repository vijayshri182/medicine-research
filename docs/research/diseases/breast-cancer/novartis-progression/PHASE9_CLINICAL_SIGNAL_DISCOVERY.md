# Phase 9 — Clinical Signal Discovery and Feature Ablation (V2, corrected)

**Date:** 2026-12-21 (local)  
**Branch/commit base:** `main` / `e6248ef` (before this phase)  
**Execution:** local only. No Kaggle. No leaderboard submission. No patient-level data committed.

## 1. Objective
Identify which clinical/treatment/longitudinal signals contribute to type-2-only progression-risk prediction using the existing shared Cox PH pipeline, before adding algorithms.

## 2. V1 correction (why redone)
V1 (earlier in this session) was invalid for decision-making:
- Used `StratifiedKFold` on event and did **not** apply seed to splits (and did not group by patient ID). “Identical folds” was not defensible.
- `HISTGRAD/RECSTATUS/META/METALOC` were mixed into disease/stage group despite Phase 0 missingness-as-outcome risk.
- “287 features” was under-specified (post-filter count).
- No full test log / diff summary / reproducibility proof.

V2 fixes: `GroupKFold` by `USUBJID` (patient-level separation), seed passed/recorded, missingness-risk proxies reported separately, baseline reproduced twice with identical fold scores.

## 3. Baseline reproduction (V2, validated)
Config: CoxPHFitter(penalizer=2.0,l1_ratio=0.0), GroupKFold(n_splits=5) by USUBJID, seed=42, fold-contained preprocessing (category maps + imputer), low-variance columns dropped per fold. Metric: Harrell C-index, **type-2-only**.

- Repro run 1 = run 2 (identical fold scores): **0.5803 ± 0.0087**, folds `[0.5840, 0.5836, 0.5669, 0.5747, 0.5922]` (authoritative: `artifacts/local/phase9/phase9_ablation_v2_results.json`), n_features=287 (input; per-fold post-variance-filter 222-225).
- n_train=1146, n_test=6 (visible), events=606, censored=540, all STUDYTYPE=2.
- Censored patients retained (Cox). No type-1 validation.

Note: earlier StratifiedKFold baseline was 0.5776 ± 0.0250; difference is due to CV scheme change (now grouped by patient). Both are local reference numbers; neither is a leaderboard claim.

## 4. Method
- Shared pipeline: `src/novartis_bc/pipeline.py` (source of truth). Ablation: `scripts/run_phase9_ablation_v2.py`.
- Machine-readable record: `artifacts/local/phase9/phase9_ablation_v2_results.json` (gitignored).
- No new algorithms. No Kaggle. No submission.

## 5. Feature groups (explicit)
| Group | n | Notes |
|---|---:|---|
| A demographic/baseline | 4 | AGEGROUP, ETHNIC, MENOSTAT, BSL* (per grouping) |
| B disease/stage core (no proxies) | 4 | STAGE/LOC/STAGEINIT/STAGEBSL etc. (core) |
| B missingness-risk proxies (separate) | 11 | HISTGRAD, RECSTATUS1-3, META, METALOC1-6 |
| C condition/performance | 7 | ecog_* (Day-99) |
| D vitals/QS longitudinal | 65 | vs_*, qs1_*, qs2_* (Day-99) |
| E ECG | 48 | ecg_* (Day-99) |
| F prior history/meds | 172 | prior_*_count + CMATC/MHSOC/MHHLG |
| G treatment | 5 | THERAPY* |
| H other baseline categories | 98 | SAEHLG/SAESOC/CTCHLG/CTCSOC |

## 6. Ablation results (V2, type-2-only, GroupKFold by patient)
| Experiment | n | CV mean | CV std | Mean diff vs baseline raw |
|---|---:|---:|---:|---:|
| Baseline raw repro (run1=run2) | 287 | 0.5803 | 0.0087 | 0.0000 |
| A demo only | 4 | 0.5490 | 0.0123 | -0.0313 |
| B disease core only (no proxies) | 4 | 0.5403 | 0.0175 | -0.0400 |
| B missingness-risk proxies only | 11 | 0.5928 | 0.0263 | +0.0126 |
| A + Bcore (no proxies) | 8 | 0.5635 | 0.0167 | -0.0167 |
| A + Bcore + Bproxy | 19 | 0.6023 | 0.0283 | +0.0221 |
| A + Bcore + treatment | 13 | 0.5691 | 0.0212 | -0.0111 |
| A + Bcore + G + C condition | 20 | 0.5795 | 0.0256 | -0.0007 |
| +D vitals/QS | 85 | 0.5595 | 0.0304 | -0.0208 |
| +E ECG | 133 | 0.5576 | 0.0293 | -0.0227 |
| +F history/meds | 305 | 0.5664 | 0.0273 | -0.0139 |
| Full all groups (incl proxies+H) | 414 | 0.5915 | 0.0231 | +0.0113 |
| Reduced clinical (no H, no proxies) | 305 | 0.5664 | 0.0273 | -0.0139 |
| Reduced clinical (no H, with proxies) | 316 | 0.5957 | 0.0251 | +0.0155 |
| Baseline raw + engineered | 414 | 0.5915 | 0.0231 | +0.0113 |

## 7. Honest interpretation
- **Reproducibility:** baseline reproduced identically (two runs). Grouped CV by patient is now used.
- **Missingness-risk proxies (HISTGRAD/RECSTATUS/META/METALOC):** show apparent lift (Bproxy alone 0.5928; A+Bcore+Bproxy 0.6023) vs core-only (A+Bcore 0.5635). This is a **risk signal**, not a clean clinical win: these fields were flagged in Phase 0 for missingness/encoding issues and may encode outcome-related missingness. They must not be treated as validated predictors without provenance review.
- **Core clinical (no proxies):** small compact set underperforms baseline raw; adding treatment/ECOG/vitals/ECG/history does not show reliable gain and sometimes worsens mean. Differences are generally within fold std.
- **Full/reduced models:** ~0.592–0.596, slightly above baseline raw but within/near fold variability; not a confirmed improvement.
- **No strong, reliable incremental signal** was found beyond baseline raw under grouped CV. This does **not** justify adding model complexity.

## 8. Limitations
- Type-2-only. No type-1 validation. No external validation. No causal claims.
- GroupKFold by patient prevents patient leakage; single study/type still limits generalization.
- Proxy columns have provenance/missingness risk; H/CM/MH/SAE/CTC categories have timing/provenance uncertainty.
- Cox penalized; collinearity/high-dimensional sparsity affects coefficients.
- Small mean differences relative to fold std (n=1146, 5 folds) are not reliable.

## 9. Recommended next steps (evidence-gated)
1. Provenance review for HISTGRAD/RECSTATUS/META/METALOC and H/CM/SAE/CTC category columns before relying on them.
2. Keep local baseline as reference; do not proliferate algorithms.
3. If any model change is tested, use same grouped CV + seed and report paired fold diffs.
4. No Kaggle/submit without explicit approval.