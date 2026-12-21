# Phase 20B — Candidate Notebook Audit (Two-Study Survival Blend, LB 0.71 claim)

- Commit: `d9da621a62b2c04f7bd05fbfaa1367760691b251`
- Scope: static audit + local data context only. **No Kaggle submission. No baseline changes. No candidate code executed.**
- Candidate source: pulled locally to `artifacts/kaggle/phase20b_candidate/` (gitignored).

## 1. Candidate identity / immutability

| Field | Value |
|---|---|
| Kernel ref | `goodpjw2008/novartis-bc-two-study-survival-blend-lb-0-71` |
| Kernel id_no | `152976095` |
| Title | `Novartis BC | Two-Study Survival Blend | LB 0.71` |
| Code file | `novartis-bc-two-study-survival-blend-lb-0-71.ipynb` |
| Kernel type / language | `notebook` / `python` |
| Public | `True` |
| Internet | `False` |
| GPU/TPU | `False` / `False` |
| Competition sources | `['novartis-breastcancer']` |
| Dataset sources | `['leoprovorov/survivalpfn-v01-offline']` |
| Kernel/model sources | `[]` / `[]` |
| Docker image | `gcr.io/kaggle-images/python@sha256:7de5e1496c568335455c8bb1f86f5c36f0591e87e92e9aa9f0eefcd07f227c66` |
| Notebook SHA-256 | `4a20fbf82aa06228b56f3ecf20f4262ee8deeface6bf28958d48ddfebbb97aa5` |
| Metadata SHA-256 | `81107efb9c40959e835149c37dd14167da8579f7bbe4f6fcb616b4a4544c2c78` |
| Notebook bytes / cells | `152433` / `24` (code=15, md=9) |

## 2. Local competition data context (for audit)

- Train rows: 1146 (STUDYTYPE counts: {'2': 1146})
- Test rows: 6 (STUDYTYPE counts: {'1': 3, '2': 3})
- Train has PROGRESS/PROGRESSDAY: True
- Test has PROGRESS/PROGRESSDAY: False
- Train/test USUBJID overlap: 0

## 3. What the notebook actually does (static evidence)

- Loads train/test via competition files (`load_split("train"/"test")`) and uses train labels only: `T,E = train.PROGRESSDAY..., train.PROGRESS...` (fits_on_train_labels=True).
- No static evidence of using test PROGRESS/PROGRESSDAY: uses_test_progress_columns=False.
- Builds features from train tables and test tables separately; final prediction is per-study (`groupby("STUDYTYPE")`) with `rank01` normalization inside each study.
- Produces `submission.csv` with columns `USUBJID,prediction` for test rows.
- "Two-study" handling is **study-specific blend weights at prediction time**; it does **not** train on labeled STUDYTYPE=1 data because train contains only STUDYTYPE=2 labeled rows.
- Final blend weights are hardcoded (leaderboard/decision-informed per notebook narrative), not selected by a locked pre-registered rule:
  - `W = {2: {"wide": .175, "trio": .0875, "day100": .0875, "probit": .40, "hz_shared": .15, "hz_clin": .1 / 3, "hz_meas": .1 / 3, "pair": .1 / 3},
     1: {"wide": .20, "trio": .10, "day100": .10, "probit": .40, "hz_shared": .20}}`

## 4. Model / feature architecture (high level)

- Ensemble of multiple public/ported components plus author's additions:
  - `wide`/`day100` (public_wide): prvsiyan/kalidenaiarys/AlekseiProvorov-derived wide clinical panel, Cox/XGB/ExtraTrees martingale components, horizon classifiers, trial PFN component.
  - `trio` (public_trio): Roman M clinical Cox trio / horizons / hazard / catboost components.
  - `probit` (public_probit): SpeedSci 5x5 stratified bagging + full-train refit, 7-family probit-rank survival ensemble over "pure biological" v3 features.
  - `hz_shared` / `hz_clin` / `hz_meas` / `pair`: author compact horizon/pairwise models.
- External dependency: SurvivalPFN checkpoint (`survivalpfn_v0.1.pt`) loaded from Kaggle input dataset `leoprovorov/survivalpfn-v01-offline` (SHA-checked in code). Also imports torch/catboost/xgboost/scipy.
- Feature scale: not a single fixed 140-feature set like Phase 19.4; multiple feature builders (wide/compact/probit/shared) with different column sets.

## 5. Validation / leakage audit

| Check | Result | Evidence / note |
|---|---|---|
| Train/test ID overlap (local data) | PASS | overlap=0 |
| Uses test labels/outcomes | No static evidence | uses_test_progress_columns=False; test has no labels |
| Fits on train labels only | PASS (static) | uses train PROGRESS/PROGRESSDAY only |
| Patient-level split in candidate CV code | PARTIAL / N/A | no GroupKFold in candidate; probit uses stratified row folds (`make_folds`) over one-row-per-patient train table (low leakage risk but different from Phase 19.4 GroupKFold-by-USUBJID) |
| CV reproducible from notebook | FAIL (as saved) | CV metrics are hardcoded JSON (`R = json.loads(...)`), figures guarded by `RERUN`; no computed fold logs/output embedded |
| Public LB claim verifiable | FAIL | title/markdown claims LB 0.71 but no local verifiable Kaggle score artifact for this kernel |
| Leaderboard-informed selection risk | HIGH | notebook states compact models scored 0.68 on public LB and keeps wide/public components for trial; weights hand-set |
| Small public test overfitting risk | HIGH | test has only 6 rows total (3 STUDYTYPE=1, 3 STUDYTYPE=2); study-averaged C on tiny public subset is noisy |
| Risk direction / format | PASS (static) | ranks within study via `rank01`; outputs USUBJID,prediction; higher implies earlier progression/higher rank |

## 6. Reproducibility

- Source/metadata available locally: True / True
- Execution log / Kaggle output available locally: False / False
- Local full reproduction feasible: False
- Blockers:
  - External offline dataset dependency: leoprovorov/survivalpfn-v01-offline (SurvivalPFN checkpoint + inference bundle) not present locally.
  - Candidate depends on packages not guaranteed in local env (torch, catboost, xgboost, scipy stack) and is designed for Kaggle runtime.
  - CV numbers in notebook are embedded as hardcoded JSON (R = json.loads(...)); validation computation is not reproduced by the saved notebook output.
  - Public LB 0.71 is a claim in title/markdown; no local Kaggle leaderboard evidence was retrieved for this kernel version.

## 7. Comparison to frozen Phase 19.4 baseline

| Dimension | Phase 19.4 baseline | Two-Study candidate |
|---|---|---|
| Model | CoxPH (lifelines), penalizer=2.0,l1_ratio=0.0 | Large multi-model ensemble (Cox ridge/XGB/ET/CatBoost/horizons/pairwise/SurvivalPFN/probit) |
| Features | 140 frozen, pruned, single builder | Multiple feature builders (wide/compact/probit/shared); much larger/heterogeneous |
| Studies / training data | Trained on labeled train (STUDYTYPE=2 only) | Trained on labeled train (STUDYTYPE=2 only); study-specific prediction weights for test STUDYTYPE 1/2 |
| Validation splits | 5-fold GroupKFold by USUBJID (patient-level) | Hardcoded CV summary; probit code uses 5x5 stratified folds (row-level, one row/patient) but not reproducibly executed here |
| Patient leakage controls | Verified | No static leakage found; but validation not independently reproduced |
| CV mean/std | 0.577255 / 0.024290 (frozen local); Kaggle v6 0.585120/0.015119 | Claimed in-notebook values only (e.g. public 4-blend 0.6346, final 0.6505 registry CV) — not independently reproduced |
| Public LB | 0.64 (submission 60213026, pending/private unavailable) | 0.71 claimed in title/markdown — unverified by local evidence |
| Reproducibility | Established (frozen runner + Kaggle v6 COMPLETE) | Blocked locally (missing SurvivalPFN offline dataset + heavy deps + hardcoded CV claims) |

## 8. Verdict

- **Verdict:** `INSUFFICIENT EVIDENCE`
- **Deserves future competition submission now?** `False`
- Rationale: No leakage signal found in static audit, but 0.71 claim is unverified, validation is not independently reproduced, weights are leaderboard-informed for a 6-row public test, and full reproduction is blocked by missing offline SurvivalPFN dataset/runtime dependencies.

### Why not PASS
- 0.71 LB is unverified from source/metadata alone; no independent reproduction.
- Validation evidence is embedded/hardcoded, not rerunnable from saved artifact in this environment.
- Blend weights are explicitly influenced by public LB behavior on a 6-row test set (high overfitting/selection risk).

### Why not FAIL
- No direct label leakage or train/test ID overlap found in static audit.
- Uses train labels only; test labels unavailable.
- Study-specific ranking/format appears compatible with competition shape.

## 9. Recommendation

- Do **not** submit this candidate now.
- If ever reconsidered, require: (a) verifiable Kaggle run/output for the exact kernel version, (b) independent reproduction in an isolated environment with the SurvivalPFN offline dataset, (c) patient-level CV comparable to Phase 19.4, (d) study-aware evaluation showing no public-LB-driven selection, (e) calibration/uncertainty/subgroup checks, and (f) explicit confirmation no test-label leakage.

## 10. Boundaries

- No Kaggle submission made.
- Phase 19.4 baseline and artifacts unchanged.
- No patient-level data exposed.
