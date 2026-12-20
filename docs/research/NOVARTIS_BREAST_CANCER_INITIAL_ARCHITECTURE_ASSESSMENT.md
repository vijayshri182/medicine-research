# Novartis Breast Cancer Progression Prediction — Initial Architecture Assessment

**Document:** `docs/research/NOVARTIS_BREAST_CANCER_INITIAL_ARCHITECTURE_ASSESSMENT.md`
**Phase:** Phase 0 (repository and architecture assessment; no implementation yet)
**Date prepared:** 2026-12-20
**Repository:** `C:\Vijay_GitHub\medicine-research`
**Branch:** `main`
**HEAD:** `de03582f8873a5d66edf55d0bb01510b752aa08c`
**Git status at assessment time:** clean working tree; untracked directory `novartis-breastcancer/` present (competition data, must not be committed)

---

## 1. Repository branch, HEAD and Git status

- Branch: `main` (only branch; `origin/HEAD -> origin/main`).
- HEAD: `de03582f8873a5d66edf55d0bb01510b752aa08c` (`docs: clarify AI-assisted patient-benefit mission`).
- Prior commit: `6759329` (`docs: initialize medicine research project plan`).
- Working tree: clean before data placement; now `novartis-breastcancer/` is untracked.
- Remote: `origin` -> `https://github.com/vijayshri182/medicine-research.git`.
- No DEV branch, no separate repository. Git strategy remains `main` only.

---

## 2. Existing architecture

The repository is a **documentation-only, governance-first research knowledge base**. There is no application code, no Python package, no tests, and no build system today.

Top-level structure:

```
medicine-research/
  AGENTS.md                 # global repo safeguards, evidence standards, Git safety
  README.md                 # mission, scope, navigation
  PROJECT_PLAN.md           # mission, phases, deliverables, risks
  PROGRESS.md               # checkpoints, next work packages
  CHANGELOG.md              # release notes
  .gitignore                # secrets/PHI/Python/editor/cache exclusions
  research/
    README.md
    evidence-methodology.md
    source-register.csv       # source registry (headers only)
    claim-ledger.csv          # claim ledger (headers only)
    diseases/
      type-2-diabetes/        # 8 markdown files (biology, remission, beta-cell, treatments, compounds, trials, gaps, README)
  templates/
    study-appraisal.md
    candidate-intervention.md
```

Conventions that any new module must follow:

- **Documentation-first.** Research content is Markdown + CSV registries. AI output is never evidence.
- **Traceability.** Material claims -> `research/source-register.csv` and/or `research/claim-ledger.csv`.
- **Evidence grading.** Hierarchy: SR/MA of RCTs, RCTs, guidelines > cohort/case-control > observational > animal/in-vitro > unverified. GRADE-like certainty.
- **Separation of evidence types.** Human vs animal vs laboratory vs hypothesis. Null/contradictory results reported.
- **Conservative terminology.** Distinguish remission/control/modification/cure; on-treatment vs medication-free.
- **No clinical advice / no treatment prescriptions / no diagnosis.**
- **Patient privacy.** No PHI/PII/credentials committed.
- **Git safety.** Intentional staging only; review diff; never force-push; never discard user changes.
- **Templates.** `templates/study-appraisal.md`, `templates/candidate-intervention.md`.

Global OpenCode standard (`~/.config/opencode/AGENTS.md`) adds per-project memory at `<repo>/.opencode/memory.md` (not yet present), inspection index, handoff persistence. No `opencode.json` in repo; memory would need manual read or instruction wiring.

---

## 3. Reusable components

| Component | Location | Reuse for breast-cancer module |
|---|---|---|
| Governance / safeguards | `AGENTS.md` | Apply verbatim; competition is not clinical advice, but same privacy/traceability rules apply. |
| Evidence methodology | `research/evidence-methodology.md` | Reuse for grading any clinical literature; competition performance is **not** clinical evidence. |
| Source register schema | `research/source-register.csv` | Reuse CSV schema; add competition sources (Kaggle page, data dictionary, papers). |
| Claim ledger schema | `research/claim-ledger.csv` | Reuse; track claims about domain shift, feature utility, model performance as hypotheses unless verified. |
| Study appraisal template | `templates/study-appraisal.md` | Reuse for any external clinical/ML paper cited. |
| Candidate intervention template | `templates/candidate-intervention.md` | Optional; less relevant; can adapt for "candidate feature/model" appraisal. |
| Disease directory pattern | `research/diseases/type-2-diabetes/` | Mirror structure for `research/diseases/breast-cancer/`. |
| `.gitignore` protections | `.gitignore` | Extend with competition-data exclusions (see §7). |

**Missing capabilities identified:**

- No code execution layer, no Python environment, no dependency manifest. Local Python is 3.13.17 with only `pytest`, `pydantic`, `PyYAML`, `pillow` (no pandas/numpy/scikit-learn). Kaggle runtime provides the ML stack; local work must remain stdlib-friendly or declare dependencies.
- No data-audit, schema-validation, or testing infrastructure.
- No survival-analysis, modelling, or submission code.
- No Kaggle notebook.
- No per-project OpenCode memory file (`.opencode/memory.md`) yet.
- No `docs/` directory (this document creates `docs/research/`).

---

## 4. Proposed competition module architecture

Suggested location (per assignment): `research/diseases/breast-cancer/novartis-progression/`. General breast-cancer knowledge should live under `research/diseases/breast-cancer/` and remain separate from competition-specific rules.

Proposed tree:

```
research/diseases/breast-cancer/
  README.md                          # breast-cancer research overview (general)
  novartis-progression/
    README.md                        # module overview, scope, boundaries
    competition-overview.md          # rules, metric, submission format, constraints
    dataset-dictionary.md            # schema, column semantics, longitudinal tables
    data-quality-report.md           # aggregate audit findings (no patient-level data)
    clinical-feature-analysis.md     # EDA, category distributions (aggregate)
    survival-analysis.md             # EDA of time-to-event, censoring
    feature-engineering.md           # feature catalogue, aggregation rules, Day-99 cutoff
    modelling-experiments.md         # candidate models, results, ablations
    validation-strategy.md           # splits, metric reproduction, uncertainty
    domain-shift.md                  # STUDYTYPE 1 vs 2 distribution analysis
    ensemble-and-submission.md       # ensembling, submission generation
    research-findings.md             # findings, limitations, open questions
    claim-ledger entries -> ../../../../research/claim-ledger.csv (shared)
    source-register entries -> ../../../../research/source-register.csv (shared)

src/ (NEW, top-level, reusable code)  # proposed; see note
  novartis_bc/
    data/                            # loaders, schema validators, joins
    features/                        # aggregation, Day-99 cutoff enforcement
    models/                          # survival model wrappers
    validation/                      # C-index, splits
    submission/                      # submission builder/validator
    utils/
tests/
  test_data_loading.py
  test_schema.py
  test_missing.py
  test_joins.py
  test_aggregation.py
  test_metric.py
  test_leakage.py
  test_alignment.py
  test_submission.py
notebooks/
  kaggle_submission.ipynb
docs/research/
  NOVARTIS_BREAST_CANCER_INITIAL_ARCHITECTURE_ASSESSMENT.md  (this file)
```

**Location decision note:** The existing repo is docs-only. Introducing `src/`, `tests/`, `notebooks/` at repo root is a structural expansion. Alternative: place code under `research/diseases/breast-cancer/novartis-progression/code/`. Recommendation: keep research docs in the disease module, and put reusable code at repo-root `src/` + `tests/` + `notebooks/` to match conventional Python project layout and make Kaggle packaging straightforward. This is a decision to confirm in review. The module docs will reference code paths.

**Governance separation:** Competition performance metrics must never be described as clinical validation. Any clinical claim about breast-cancer progression requires primary sources in the source register. The model is a ranking tool for a competition, not a clinical decision system.

---

## 5. Data-handling strategy

Confirmed data location: `C:\Vijay_GitHub\medicine-research\novartis-breastcancer\` (must remain excluded from Git).

### 5.1 File inventory (19 CSV files)

Root:
- `train.csv` — 1,146 rows × 295 columns (all `STUDYTYPE = 2`).
- `test.csv` — 6 placeholder rows × 293 columns (synthetic; real hidden cohort ~920).
- `sample_submission.csv` — 6 rows × 2 (`USUBJID`, `prediction`).

`train/` (8 longitudinal tables):
- `VS.csv` — 4,632 rows × 7, 1,120 patients.
- `ECOG.csv` — 4,311 rows × 3, 1,041 patients.
- `ECG.csv` — 2,324 rows × 9, 930 patients.
- `QS1.csv` — 1,336 rows × 5, 889 patients.
- `QS2.csv` — 1,335 rows × 4, 887 patients.
- `PriorMED.csv` — 1,180 rows × 7, 622 patients.
- `PriorRAD.csv` — 738 rows × 5, 600 patients.
- `PriorSUR.csv` — 909 rows × 3, 725 patients.

`test/` (same 8 tables, placeholder scale):
- `VS.csv` 8 rows, `ECOG.csv` 7, `ECG.csv` 6, `QS1.csv` 6, `QS2.csv` 6, `PriorMED.csv` 4, `PriorRAD.csv` 3, `PriorSUR.csv` 4.

### 5.2 Targets and identifiers

- Targets: `PROGRESS` (event indicator), `PROGRESSDAY` (event/censoring time). Present only in `train.csv`.
- Identifier: `USUBJID` (links all tables). Must be treated as an opaque key; never used for re-identification; never committed.
- Baseline: `STUDYTYPE`, demographics, staging, metastasis location, histologic grade, AE/SAE/CTC/MH/CM counts and category flags, therapies 1–5, plus longitudinal tables.

### 5.3 Critical data characteristics (confirmed by inspection)

- Training contains **only `STUDYTYPE = 2`** (1,146/1,146). Hidden test contains both study types (~574 type 2, ~346 type 1) per competition description; visible test has 3/3 split (placeholder).
- `THERAPY5` is all-zero in training (1,146/1,146 = 0) — confirmed. The five therapy columns: THERAPY1=1 in 238, THERAPY2=1 in 870, THERAPY3=1 in 61, THERAPY4=1 in 15, THERAPY5=0 in all. The 59 "study-specific alias" columns (e.g., SAEHLG_13/22, CTCHLG_* gaps, MHHLG_* gaps, CMATC_65) are structurally sparse/zero in training and may be active in study type 1. Must be treated as potentially informative, not dropped blindly.
- `QRSINTERV` and `PRINTERV` are missing for study type 1 (confirmed on placeholder test rows: type 1 rows have blank QRS/PR; type 2 rows have values). Structurally unavailable, not random missing.
- Progression: 606 events / 540 censored (52.9% event rate). `PROGRESSDAY` range 100–2,515 (events 100–2,035; censored 100–2,515). Minimum 100 (consistent with Day-99 feature cutoff + follow-up).
- `STAGEINITDAY` etc. require Day-99 availability check (Phase 2).
- 204 of 295 baseline columns have at least one blank in training (sparse one-hot category flags). Blanks are structural (category not present), not random missing — must not be globally imputed to zero without distinguishing "not applicable/absent" from "missing".
- ECG extremes observed: QTCFTIME 330.2–952.9, QRS 7–456, PR 50–882, HR 42–146. Non-numeric/extreme values require careful handling (may be sentinel/masked values).
- Longitudinal coverage: VS 1,120/1,146 patients (97.7%), ECOG 1,041 (90.8%), ECG 930 (81.2%), QS1 889, QS2 887, PriorMED 622, PriorRAD 600, PriorSUR 725. Missing-patient handling must be explicit (structurally no data vs not recorded).
- Duplicate/ID checks and referential integrity are Phase 2 deliverables; not yet run.

### 5.4 Data protection requirements

- Original CSVs must never be modified, moved, renamed, or deleted.
- `novartis-breastcancer/` must be added to `.gitignore` (Phase 1 first action) and never staged.
- No patient-level data, derived patient-level data, predictions, or private competition files committed or pushed.
- Research reports committed to Git contain aggregate statistics and methodology only.
- Do not attempt re-identification; do not infer hidden test outcomes; do not label test rows.
- Follow Kaggle data-use restrictions.

### 5.5 Missing/expected file check

All 19 expected files present (8 train longitudinal + train.csv + 8 test longitudinal + test.csv + sample_submission.csv). No unexpected files. Row/column counts match competition description (training 1,146; visible test 6 placeholder).

---

## 6. Experiment architecture

### 6.1 Data pipeline (to build in Phase 2+)

1. **Loader** discovers files dynamically relative to a configurable data root (no hardcoded paths/counts/IDs). Supports Kaggle input mount (`/kaggle/input/...`) and local path.
2. **Schema validator** checks required columns, types, row-count sanity (non-empty), ID uniqueness, referential integrity.
3. **Longitudinal joiner** aggregates per patient with explicit Day-99 cutoff: only records with day ≤ 99 (and prior-history records whose relevant interval ends ≤ 99 / or baseline prior history) may contribute. Need to define cutoff semantics per table:
   - VS/ECOG/ECG/QS: keep observations with day ≤ 99.
   - PriorMED/PriorRAD/PriorSUR: keep records with start day ≤ 99 (and handle ongoing treatments).
4. **Feature aggregator** produces one row per patient, aligned to `train.csv`/`test.csv` columns.
5. **Missingness handler** distinguishes zero / missing / not applicable / masked / structurally unavailable; no blanket blank→0.
6. **Leakage guard** excludes `PROGRESS`, `PROGRESSDAY` from features; asserts no target-derived columns.

### 6.2 Candidate models (subject to suitability, not popularity)

- Cox Proportional Hazards (lifelines / scikit-survival).
- Regularized Cox (elastic-net).
- Random Survival Forest.
- Gradient-boosted survival (XGBoost/CatBoost survival objectives, or scikit-survival GB).
- Ensembles where justified by validation.

Model selection must be driven by reproduced domain-stratified C-index on validation, stability, and overfitting, not by leaderboard.

### 6.3 Feature sets to compare

- Baseline-only (tabular wide).
- Baseline + longitudinal aggregates (VS vitals trends, ECOG trajectory, ECG, QS scores).
- Baseline + prior history (meds/radiation/surgery).
- Domain-aware features for study type (THERAPY5, alias columns, QRS/PR availability indicators).

### 6.4 Longitudinal value-add test

Explicitly test whether longitudinal info improves C-index over baseline (ablation). Report effect size and stability.

---

## 7. Validation strategy

- **Patient-level splits** (group by `USUBJID`), reproducible seeds, no record-level leakage.
- **Survival-aware** splitting (stratify by event status / time quantiles where possible).
- **Metric:** reproduce Harrell's C-index (concordance) with tie handling; domain-stratified C-index = aggregate over study-type strata (weights by stratum size or as competition specifies — verify exact weighting from competition docs/forum).
- **STUDYTYPE 1 gap:** Training has no labelled type-1 patients. Validation on type-2 only cannot establish type-1 performance. We will:
  - Report type-2 validation metrics with uncertainty (bootstrap CI).
  - Perform distribution/domain-shift analysis (feature distributions, missingness, alias-column activity) to assess transferability, clearly labelled as distribution analysis, not labelled performance.
  - Never invent type-1 performance numbers.
- **Overfitting controls:** nested CV or repeated splits; report variance across seeds.
- **Calibration diagnostics** where appropriate (not required by metric but useful for risk interpretation).
- **Feature importance / interpretability** for safety and sanity (SHAP/permutation), without clinical overclaim.

---

## 8. Risks and unresolved questions

1. **Domain transfer (highest risk).** No labelled type-1 training data; type-1 ~37.6% of hidden test. Performance on type-2 validation does not imply type-1 performance. Mitigation: distribution analysis, domain-aware features, conservative modelling, explicit documentation of uncertainty.
2. **Metric exactness.** Domain-stratified C-index weighting/tie handling must be reproduced exactly; competition metric details to verify against official description/forum. Risk of invalid local comparison.
3. **Day-99 leakage.** Must enforce that no post-Day-99 information (or target) enters features. Requires careful per-table cutoff and audit.
4. **Structural missingness vs true missing.** 204 sparse columns; blanket imputation would distort. Need explicit missingness taxonomy and per-feature handling.
5. **ECG non-numeric/extreme values.** May be sentinel/masked; need investigation before numeric coercion.
6. **Alias columns.** 59 columns sparse in training but possibly active in type 1; dropping them loses transfer signal; keeping them risks noise. Need ablation.
7. **Environment parity.** Local lacks pandas/numpy/sklearn; development and testing split between stdlib (local) and Kaggle runtime. Need dependency manifest and Kaggle-first execution plan.
8. **Reproducibility.** Kaggle runs with internet disabled, 9-hour CPU/GPU limit; code must be self-contained and deterministic.
9. **Governance.** Ensure competition work does not drift into clinical claims; leaderboard is not clinical evidence.
10. **Data protection.** Risk of accidentally staging `novartis-breastcancer/`; `.gitignore` not yet updated (Phase 1 first action). Until then, rely on explicit path staging.

Unresolved questions for review:
- Confirm module location (`research/diseases/breast-cancer/novartis-progression/`) vs a top-level `competitions/` area.
- Confirm code location (repo-root `src/`/`tests/`/`notebooks/` vs inside module).
- Confirm whether to install a local Python ML environment (venv) for development, or develop directly against Kaggle.
- Confirm whether to create `.opencode/memory.md` now.
- Confirm exact competition metric weighting (to verify).

---

## 9. Implementation plan (phases)

- **Phase 0 (this document):** assessment only. ✅
- **Phase 1:** Module scaffolding + data protection: create directories/files, update `.gitignore` to exclude `novartis-breastcancer/`, `data/`, `*.parquet`, model artifacts, submissions; add dependency manifest; add `.opencode/memory.md`.
- **Phase 2:** Data audit pipeline + schema validation + missingness taxonomy + referential integrity + Day-99 availability audit; aggregate data-quality report.
- **Phase 3:** Survival EDA + baseline Cox model + metric reproduction + patient-level splits.
- **Phase 4:** Feature engineering (longitudinal aggregation, prior history, domain-aware) + ablations.
- **Phase 5:** Advanced models + domain-shift experiments.
- **Phase 6:** Validation, comparison, ensemble research + uncertainty.
- **Phase 7:** Kaggle notebook + submission pipeline + submission validator.
- **Phase 8:** Final audit, docs, tests, commit, push.

Each phase ends with tests run and documented; no phase is claimed complete without evidence.

---

## 10. Exact next implementation steps (pending review)

1. Create module directory skeleton and placeholder docs.
2. Update `.gitignore` to exclude `novartis-breastcancer/`, `data/`, `artifacts/`, `submissions/`, `*.parquet`, `*.pkl`, `*.joblib`, `*.csv` outputs under module.
3. Add `requirements.txt` (or `pyproject.toml`) pinning Kaggle-compatible versions: pandas, numpy, scikit-learn, scikit-survival, lifelines, xgboost, catboost, lightgbm, shap.
4. Implement stdlib-first data loader + schema validator with tests (local runnable).
5. Initialize `.opencode/memory.md` with inspection index.
6. Run initial data audit and produce aggregate report.

**No code changes have been made in Phase 0.** Awaiting review before Phase 1.
