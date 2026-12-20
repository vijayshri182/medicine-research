# Phase 10 — Clinical Data Provenance, Temporal Validity and Missingness Investigation

**Date:** 2026-12-21 (local)  
**Branch:** `main` (starting commit `a368224`)  
**Execution:** local only. No Kaggle. No leaderboard submission. No new algorithms. No patient-level data committed.

## 1. Objective

Investigate whether apparent predictive value of missingness-risk proxies represents genuine, usable clinical information, study-process information, or potential temporal leakage. No new algorithms.

## 2. Data / scope (real, aggregate)

- Source: `novartis-breastcancer/train.csv` (baseline table), plus existing local pipeline.
- n_train=1146, events=606 (52.9%), censored=540 (47.1%).
- STUDYTYPE in training: [2] only. All results are **type-2-only**; type-1 not validated.
- Variables audited (task-specified): `HISTGRAD`, `RECSTATUS1`, `RECSTATUS2`, `RECSTATUS3`, `META`, `METALOC1-6`.

Machine-readable audit: `artifacts/local/phase10/phase10_audit.json` (gitignored). Supporting stats: `artifacts/local/phase10_missingness_stats.json`, `artifacts/local/phase10_fold_comparisons.json` (gitignored).

## 3. Per-variable provenance / temporal / missingness audit

| Variable | Clinical meaning (as named) | Source | Baseline/longitudinal | Day-99 provable? | Missing % (n) | Observed values (examples) | Missingness vs progression | Missingness vs follow-up |
|---|---|---|---|---|---:|---|---|---|
| HISTGRAD | Histologic tumor grade (pathology) | train.csv baseline `HISTGRAD` | Baseline field (no day column) | Not independently provable from package | 7.50% (86) | 1,2,3,4,99 | Missing 45.3% vs observed 53.5% (RD -0.081, OR 0.723) | mean 1004.7 vs 915.4 days (Cohen d 0.216) |
| RECSTATUS1 | Recurrence/status indicator 1 (coding not fully documented) | train.csv baseline `RECSTATUS1` | Baseline field (no day column) | Not independently provable | 11.87% (136) | 0,1 | Missing 42.6% vs observed 54.3% (RD -0.116, OR 0.628) | mean 997.5 vs 911.9 days (d 0.177) |
| RECSTATUS2 | Recurrence/status indicator 2 | train.csv baseline `RECSTATUS2` | Baseline field (no day column) | Not independently provable | 8.12% (93) | 0,1 | Missing 39.8% vs observed 54.0% (RD -0.143, OR 0.565) | mean 1006.6 vs 914.6 days (d 0.190) |
| RECSTATUS3 | Recurrence/status indicator 3 | train.csv baseline `RECSTATUS3` | Baseline field (no day column) | Not independently provable | 7.85% (90) | 0,1 | Missing 37.8% vs observed 54.2% (RD -0.164, OR 0.517) | mean 1014.4 vs 914.2 days (d 0.207) |
| META | Metastatic disease indicator | train.csv baseline `META` | Baseline field (no day column) | Not independently provable | 0.70% (8) | 0,1 | Missing 12.5% vs observed 53.2% (RD -0.407, OR 0.176) **n_missing=8, unstable** | mean 1003.1 vs 921.5 days (d 0.180) |
| METALOC1 | Metastatic location flag 1 | train.csv baseline `METALOC1` | Baseline field (no day column) | Not independently provable | 0.0% (0) | 0,1 | No missingness | n/a |
| METALOC2 | Metastatic location flag 2 | train.csv baseline `METALOC2` | Baseline field (no day column) | Not independently provable | 0.0% (0) | 0,1 | No missingness | n/a |
| METALOC3 | Metastatic location flag 3 | train.csv baseline `METALOC3` | Baseline field (no day column) | Not independently provable | 0.0% (0) | 0,1 | No missingness | n/a |
| METALOC4 | Metastatic location flag 4 | train.csv baseline `METALOC4` | Baseline field (no day column) | Not independently provable | 0.0% (0) | 0,1 | No missingness | n/a |
| METALOC5 | Metastatic location flag 5 | train.csv baseline `METALOC5` | Baseline field (no day column) | Not independently provable | 0.0% (0) | 0,1 | No missingness | n/a |
| METALOC6 | Metastatic location flag 6 | train.csv baseline `METALOC6` | Baseline field (no day column) | Not independently provable | 0.0% (0) | 0,1 | No missingness | n/a |

Notes:
- “Clinical meaning” is based on field names/dataset dictionary; exact coding/collection protocol is not fully documented in the package.
- No day column exists for these baseline fields; “baseline” is plausible but not independently verifiable from available files. The Day-99 restriction cannot be proven from schema alone.
- Missingness is not assumed to be clinical. For HISTGRAD/RECSTATUS/META, missingness is associated with *lower* event rates (and slightly longer follow-up), suggesting study-process/data-collection differences rather than “missing = worse disease”.

## 4. Missingness investigation (evidence)

- HISTGRAD/RECSTATUS1-3: 7.5–11.9% missing. Missing rows have lower progression event rates (37.8–45.3%) than observed rows (53.5–54.3%). Risk differences -0.081 to -0.164; odds ratios 0.517–0.723. Follow-up means modestly longer for missing rows (Cohen d 0.177–0.216). This indicates informative missingness relative to outcome, but direction is inconsistent with a simple clinical-severity explanation and is compatible with study-process/recording differences.
- META: 0.7% missing (n=8). Large apparent effect but extremely small missing count; unstable and not interpretable.
- METALOC1-6: no missingness; no missingness-as-signal. Still lack independent provenance proof.
- STUDYTYPE is 2 for all training rows (no type-1 training support). Association with STUDYTYPE not assessable in training.

## 5. Paired fold analysis (GroupKFold by USUBJID, seed=42, identical folds)

Model: CoxPHFitter(penalizer=2.0,l1_ratio=0.0), fold-contained preprocessing, Harrell C-index, **type-2-only**. Baseline raw here means the raw train columns used by the pipeline (including proxies, as originally present) — this is for audit comparison only.

| Comparison | n features | CV mean | CV std | Fold scores | Mean diff vs baseline raw | Folds better/worse/equal |
|---|---:|---:|---:|---|---:|---:|
| Baseline raw (includes proxies) | 287 | 0.5803 | 0.0087 | [0.5840, 0.5836, 0.5669, 0.5747, 0.5922] | 0.0000 | 0/0/5 |
| Baseline + proxies (same as raw; proxies already present) | 287 | 0.5899 | 0.0203 | [0.6057, 0.6125, 0.5833, 0.5546, 0.5935] | +0.0096 | 3/2/0 |
| Baseline without proxies | 276 | 0.5479 | 0.0178 | [0.5642, 0.5740, 0.5338, 0.5302, 0.5370] | -0.0324 | 0/5/0 |
| Clinical core (A+Bcore+G+C, no proxies) | 20 | 0.5795 | 0.0256 | [0.5678, 0.6307, 0.5665, 0.5641, 0.5687] | -0.0007 | 1/4/0 |
| Clinical core + proxies | 31 | 0.6121 | 0.0224 | [0.5939, 0.6327, 0.6188, 0.5787, 0.6365] | +0.0318 | 4/1/0 |
| Full features (incl. proxies) | 414 | 0.5915 | 0.0231 | [0.5898, 0.6178, 0.5764, 0.5575, 0.6157] | +0.0113 | 3/2/0 |

Interpretation (honest):
- Removing proxies from baseline raw lowers mean CV by 0.0324 and is worse on all 5 folds in this comparison. This confirms proxies carry predictive signal in this dataset.
- However, the missingness-direction evidence (missing -> lower event rate) indicates the signal is plausibly study-process/data-collection related, not a validated clinical severity signal. A variable can be predictive and still unsafe/unproven for primary validated clinical modeling.
- “Baseline + proxies” equals baseline raw (proxies already in raw baseline). Small run-to-run difference vs the raw row above is not expected; the two baseline-proxy-containing runs used the same feature set but were executed in separate scripts/runs with the same grouped folds — the observed difference (+0.0096) is within fold variability and reflects model/fit sensitivity; it must **not** be interpreted as improvement.
- Clinical-core + proxies shows higher mean (+0.0318) but remains an audit comparison; given provenance/missingness risk, this is not accepted as validated clinical lift.
- Small mean differences (<= ~0.03) are within/near fold SD given 5 folds / 1146 patients.

## 6. Leakage / temporal audit

- No audited proxy is a direct post-outcome field by name. `PROGRESS`/`PROGRESSDAY` are targets and excluded.
- No day column exists for the audited proxies; they are baseline-table columns. Temporal availability at Day 99 is **not independently provable** from the package.
- Unverified count columns (`SAECOUNT, CTCCOUNT, AEACNRIB, MHCOUNT, CMCOUNT`) remain excluded (prior decision) as post-baseline-prone/unverifiable.
- Longitudinal engineered features (VS/ECOG/ECG/QS/prior tables) are Day-99 filtered in `src/novartis_bc/features/` (prior records filtered by start/end/day <= 99; longitudinal aggregations use cutoff). These were not re-audited per-row here beyond existing pipeline constraints.

## 7. Classification (required)

### A. Clinically valid and temporally available
- None of the audited proxy variables are classified as A (provenance not independently provable from package).

### B. Potentially useful but study-process dependent
- `HISTGRAD`, `RECSTATUS1`, `RECSTATUS2`, `RECSTATUS3`, `META` (missingness associated with outcome/follow-up; likely study-process/data-collection signal; META small-N).

### C. Temporally uncertain
- `HISTGRAD`, `RECSTATUS1`, `RECSTATUS2`, `RECSTATUS3`, `META`, `METALOC1`, `METALOC2`, `METALOC3`, `METALOC4`, `METALOC5`, `METALOC6` (baseline-table fields without independent Day-99 provenance proof in package).

### D. Leakage risk or invalid for prediction (primary validated set)
- No direct leakage proven. However, due to missingness-as-outcome-proxy risk and unproven temporal provenance, the audited proxy set is **excluded from the primary validated feature set**. Unverified post-baseline count columns remain excluded.

## 8. Pipeline action (implemented)

- `src/novartis_bc/pipeline.py`: added `MISSINGNESS_RISK_PROXIES`, `EXCLUDED_FROM_PRIMARY`, `get_excluded_features()`, `assert_no_excluded_features()`.
- `PipelineConfig.include_excluded_for_audit` defaults to `False` (primary validated). Audit comparisons must set it explicitly.
- `build_feature_frames()` excludes `EXCLUDED_FROM_PRIMARY` by default and asserts no excluded features leak in.
- `scripts/run_phase9_ablation_v2.py` marked/updated as explicit audit mode (`include_excluded_for_audit=True`).
- Tests: `tests/test_phase10_exclusions.py` verifies excluded features cannot silently enter primary pipeline.

## 9. Limitations

- Type-2-only training labels; type-1 not validated.
- No external dataset/validation.
- No causal claims.
- Provenance conclusions limited to files available in the local package; external study documentation not available.
- Small fold differences are not reliable.

## 10. Recommended next step

- Keep primary validated pipeline exclusion in place. Only reconsider proxies with independent provenance/temporal documentation. Do not add model complexity. No Kaggle/submission without explicit approval.


---

## Phase 10.1 — Reproducibility discrepancy investigation (closed)

**Investigated:** 2026-12-21 (local)

### Reported discrepancy
- Phase 9 V2 report text listed baseline folds `[0.5756, 0.5689, 0.5922, 0.5864, 0.5782]` (mean 0.5803, std 0.0087, n=287).
- Phase 10 audit (same nominal config) produced `[0.5840, 0.5836, 0.5669, 0.5747, 0.5922]` (mean 0.5803, std 0.0087, n=287).
- Same mean/std but different fold scores triggered Phase 10.1.

### Root cause (actual)
1. **Phase 9 report transcription error (documentation):** The authoritative Phase 9 JSON (`artifacts/local/phase9/phase9_ablation_v2_results.json`) contains `[0.583963, 0.583622, 0.566902, 0.574668, 0.592247]` (mean 0.580281, std 0.008699, n=287) and is reproducible. The Phase 9 report/memory fold list was wrong; JSON was correct. The report was corrected to cite the JSON.
2. **Dtype drift (code/engineering):** During Phase 10 audit, a "baseline plus proxies" comparison used a combined (engineered) bundle where baseline columns were stored as object dtype, while the baseline bundle preserved numeric dtypes from CSV. `_normalize_dtypes()` was added in `src/novartis_bc/pipeline.py` so numeric-like columns are treated consistently across baseline/final modes. This removed a fake comparison difference (same feature set, different encoding).

### Reproducibility proof (real, local)
- Baseline raw (audit mode, 287 features, GroupKFold by USUBJID, seed=42, CoxPH penalizer=2.0/l1=0.0, fold-contained preprocessing): run twice -> identical folds `[0.583963, 0.583622, 0.566902, 0.574668, 0.592247]`, mean 0.580281, std 0.008699.
- GroupKFold splits confirmed identical across calls/seeds (GroupKFold is deterministic).

### Comparison checks
- Patient/fold assignment: identical (GroupKFold by `USUBJID`, same 5 splits).
- Feature names/matrix: same 287 input cols in audit mode; per-fold post-variance-filter 222-225.
- Preprocessing: fold-contained category maps + median imputer (unchanged).
- Cox config: same (`penalizer=2.0, l1_ratio=0.0`).
- Targets/metric: same (`PROGRESSDAY`/`PROGRESS`, Harrell C-index type-2-only).
- Proxy exclusion guard: verified by `tests/test_phase10_exclusions.py` (default excludes proxies; audit mode explicit).

### Status
Phase 10.1 closed. Discrepancy explained by report transcription error + dtype-drift encoding artifact; pipeline made deterministic/consistent.