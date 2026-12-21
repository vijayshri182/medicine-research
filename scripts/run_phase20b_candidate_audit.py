"""Phase 20B - static audit of candidate Kaggle notebook (no submission, no training).

Reads the locally pulled candidate notebook/metadata (artifacts/kaggle/phase20b_candidate, gitignored)
and local competition data summary. Writes:
- artifacts/local/phase20b/phase20b_candidate_audit.json (gitignored)
- docs/research/diseases/breast-cancer/novartis-progression/phase20/PHASE20B_CANDIDATE_AUDIT.md

Does NOT execute candidate code, does NOT submit, does NOT change Phase 19.4 baseline.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAND_DIR = ROOT / "artifacts/kaggle/phase20b_candidate"
NB_PATH = CAND_DIR / "novartis-bc-two-study-survival-blend-lb-0-71.ipynb"
META_PATH = CAND_DIR / "kernel-metadata.json"
DATA_ROOT = ROOT / "novartis-breastcancer"
OUT_JSON = ROOT / "artifacts/local/phase20b/phase20b_candidate_audit.json"
OUT_MD = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase20/PHASE20B_CANDIDATE_AUDIT.md"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git_sha() -> str:
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else "unknown"
    except Exception:
        return "unknown"


def load_cells(nb: dict):
    code = []
    md = []
    for c in nb.get("cells", []):
        src = "".join(c.get("source", []))
        if c.get("cell_type") == "code":
            code.append(src)
        elif c.get("cell_type") == "markdown":
            md.append(src)
    return code, md


def main() -> None:
    if not NB_PATH.exists() or not META_PATH.exists():
        raise SystemExit(f"Missing pulled candidate files under {CAND_DIR}")

    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    meta = json.loads(META_PATH.read_text(encoding="utf-8"))
    code_cells, md_cells = load_cells(nb)
    all_code = "\n\n".join(code_cells)
    all_md = "\n\n".join(md_cells)

    weights_m = re.search(r"W\s*=\s*(\{2:\s*\{[^}]+\},\s*1:\s*\{[^}]+\}\})", all_code, re.S)
    weights_text = weights_m.group(1) if weights_m else None

    # local data facts (safe aggregates only)
    import pandas as pd
    train = pd.read_csv(DATA_ROOT / "train.csv")
    test = pd.read_csv(DATA_ROOT / "test.csv")

    audit = {
        "phase": "Phase 20B - Candidate notebook audit",
        "git_sha": git_sha(),
        "candidate": {
            "kernel_ref": meta.get("id"),
            "kernel_id_no": meta.get("id_no"),
            "title": meta.get("title"),
            "code_file": meta.get("code_file"),
            "language": meta.get("language"),
            "kernel_type": meta.get("kernel_type"),
            "is_private": meta.get("is_private"),
            "enable_gpu": meta.get("enable_gpu"),
            "enable_tpu": meta.get("enable_tpu"),
            "enable_internet": meta.get("enable_internet"),
            "dataset_sources": meta.get("dataset_sources"),
            "kernel_sources": meta.get("kernel_sources"),
            "competition_sources": meta.get("competition_sources"),
            "model_sources": meta.get("model_sources"),
            "docker_image": meta.get("docker_image"),
            "notebook_sha256": sha256(NB_PATH),
            "metadata_sha256": sha256(META_PATH),
            "notebook_bytes": NB_PATH.stat().st_size,
            "cell_count": len(nb.get("cells", [])),
            "code_cell_count": len(code_cells),
            "markdown_cell_count": len(md_cells),
        },
        "local_data_context": {
            "train_rows": int(len(train)),
            "test_rows": int(len(test)),
            "train_studytype_counts": {str(k): int(v) for k, v in train["STUDYTYPE"].value_counts().sort_index().items()},
            "test_studytype_counts": {str(k): int(v) for k, v in test["STUDYTYPE"].value_counts().sort_index().items()},
            "train_has_progress_labels": bool({"PROGRESS", "PROGRESSDAY"}.issubset(train.columns)),
            "test_has_progress_labels": bool({"PROGRESS", "PROGRESSDAY"}.issubset(test.columns)),
            "train_test_id_overlap": int(len(set(train["USUBJID"].astype(str)) & set(test["USUBJID"].astype(str)))),
        },
        "static_code_findings": {
            "uses_test_progress_columns": bool(re.search(r"test\[.?[\"'](PROGRESSDAY|PROGRESS)[\"']\]|ttabs\[.?[\"'](PROGRESSDAY|PROGRESS)[\"']\]", all_code)),
            "fits_on_train_labels": ("train.PROGRESSDAY.values.astype(float), train.PROGRESS.values.astype(int)" in all_code),
            "loads_train_split": ('load_split("train")' in all_code),
            "loads_test_split": ('load_split("test")' in all_code),
            "predicts_per_study_group": ("groupby(\"STUDYTYPE\")" in all_code),
            "uses_rank01": ("rank01(" in all_code),
            "writes_submission_csv": ('to_csv("submission.csv"' in all_code),
            "submission_columns": ["USUBJID", "prediction"] if 'columns=["USUBJID"' not in all_code and '"USUBJID": test.USUBJID.values, "prediction": pred' in all_code else "unknown",
            "hardcoded_cv_results_json": ("R = json.loads" in all_code),
            "rerun_guard_skips_figures_validation": ('RERUN = bool(os.getenv("KAGGLE_IS_COMPETITION_RERUN"))' in all_code),
            "contains_lb_claim_071": ("LB 0.71" in all_code or "LB 0.71" in all_md),
            "contains_lb_claims_other": sorted(set(re.findall(r"LB\s*0\.\d+", all_code + "\n" + all_md))),
            "weights_hardcoded": weights_text is not None,
            "weights_text": weights_text,
            "uses_groupkfold": ("GroupKFold" in all_code),
            "uses_make_folds_stratified": ("def make_folds(" in all_code),
            "probit_runs_full_main": ("q.main()" in all_code),
            "uses_survivalpfn_checkpoint": ("survivalpfn_v0.1.pt" in all_code),
            "uses_external_offline_dataset": bool(meta.get("dataset_sources")),
            "imports_torch_catboost_xgboost": all(x in all_code for x in ["import torch", "CatBoost", "xgboost"]),
        },
        "reproducibility": {
            "source_available_locally": True,
            "metadata_available_locally": True,
            "execution_log_available_locally": False,
            "kaggle_output_available_locally": False,
            "local_full_reproduction_feasible": False,
            "blockers": [
                "External offline dataset dependency: leoprovorov/survivalpfn-v01-offline (SurvivalPFN checkpoint + inference bundle) not present locally.",
                "Candidate depends on packages not guaranteed in local env (torch, catboost, xgboost, scipy stack) and is designed for Kaggle runtime.",
                "CV numbers in notebook are embedded as hardcoded JSON (R = json.loads(...)); validation computation is not reproduced by the saved notebook output.",
                "Public LB 0.71 is a claim in title/markdown; no local Kaggle leaderboard evidence was retrieved for this kernel version.",
            ],
        },
        "verdict": {
            "label": "INSUFFICIENT EVIDENCE",
            "deserves_future_submission": False,
            "rationale_short": "No leakage signal found in static audit, but 0.71 claim is unverified, validation is not independently reproduced, weights are leaderboard-informed for a 6-row public test, and full reproduction is blocked by missing offline SurvivalPFN dataset/runtime dependencies.",
        },
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(audit, indent=2), encoding="utf-8")

    c = audit["candidate"]
    d = audit["local_data_context"]
    s = audit["static_code_findings"]
    v = audit["verdict"]
    md = f"""# Phase 20B — Candidate Notebook Audit (Two-Study Survival Blend, LB 0.71 claim)

- Commit: `{audit['git_sha']}`
- Scope: static audit + local data context only. **No Kaggle submission. No baseline changes. No candidate code executed.**
- Candidate source: pulled locally to `artifacts/kaggle/phase20b_candidate/` (gitignored).

## 1. Candidate identity / immutability

| Field | Value |
|---|---|
| Kernel ref | `{c['kernel_ref']}` |
| Kernel id_no | `{c['kernel_id_no']}` |
| Title | `{c['title']}` |
| Code file | `{c['code_file']}` |
| Kernel type / language | `{c['kernel_type']}` / `{c['language']}` |
| Public | `{c['is_private'] is False}` |
| Internet | `{c['enable_internet']}` |
| GPU/TPU | `{c['enable_gpu']}` / `{c['enable_tpu']}` |
| Competition sources | `{c['competition_sources']}` |
| Dataset sources | `{c['dataset_sources']}` |
| Kernel/model sources | `{c['kernel_sources']}` / `{c['model_sources']}` |
| Docker image | `{c['docker_image']}` |
| Notebook SHA-256 | `{c['notebook_sha256']}` |
| Metadata SHA-256 | `{c['metadata_sha256']}` |
| Notebook bytes / cells | `{c['notebook_bytes']}` / `{c['cell_count']}` (code={c['code_cell_count']}, md={c['markdown_cell_count']}) |

## 2. Local competition data context (for audit)

- Train rows: {d['train_rows']} (STUDYTYPE counts: {d['train_studytype_counts']})
- Test rows: {d['test_rows']} (STUDYTYPE counts: {d['test_studytype_counts']})
- Train has PROGRESS/PROGRESSDAY: {d['train_has_progress_labels']}
- Test has PROGRESS/PROGRESSDAY: {d['test_has_progress_labels']}
- Train/test USUBJID overlap: {d['train_test_id_overlap']}

## 3. What the notebook actually does (static evidence)

- Loads train/test via competition files (`load_split("train"/"test")`) and uses train labels only: `T,E = train.PROGRESSDAY..., train.PROGRESS...` (fits_on_train_labels={s['fits_on_train_labels']}).
- No static evidence of using test PROGRESS/PROGRESSDAY: uses_test_progress_columns={s['uses_test_progress_columns']}.
- Builds features from train tables and test tables separately; final prediction is per-study (`groupby("STUDYTYPE")`) with `rank01` normalization inside each study.
- Produces `submission.csv` with columns `USUBJID,prediction` for test rows.
- "Two-study" handling is **study-specific blend weights at prediction time**; it does **not** train on labeled STUDYTYPE=1 data because train contains only STUDYTYPE=2 labeled rows.
- Final blend weights are hardcoded (leaderboard/decision-informed per notebook narrative), not selected by a locked pre-registered rule:
  - `W = {weights_text}`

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
| Train/test ID overlap (local data) | PASS | overlap={d['train_test_id_overlap']} |
| Uses test labels/outcomes | No static evidence | uses_test_progress_columns={s['uses_test_progress_columns']}; test has no labels |
| Fits on train labels only | PASS (static) | uses train PROGRESS/PROGRESSDAY only |
| Patient-level split in candidate CV code | PARTIAL / N/A | no GroupKFold in candidate; probit uses stratified row folds (`make_folds`) over one-row-per-patient train table (low leakage risk but different from Phase 19.4 GroupKFold-by-USUBJID) |
| CV reproducible from notebook | FAIL (as saved) | CV metrics are hardcoded JSON (`R = json.loads(...)`), figures guarded by `RERUN`; no computed fold logs/output embedded |
| Public LB claim verifiable | FAIL | title/markdown claims LB 0.71 but no local verifiable Kaggle score artifact for this kernel |
| Leaderboard-informed selection risk | HIGH | notebook states compact models scored 0.68 on public LB and keeps wide/public components for trial; weights hand-set |
| Small public test overfitting risk | HIGH | test has only 6 rows total (3 STUDYTYPE=1, 3 STUDYTYPE=2); study-averaged C on tiny public subset is noisy |
| Risk direction / format | PASS (static) | ranks within study via `rank01`; outputs USUBJID,prediction; higher implies earlier progression/higher rank |

## 6. Reproducibility

- Source/metadata available locally: {audit['reproducibility']['source_available_locally']} / {audit['reproducibility']['metadata_available_locally']}
- Execution log / Kaggle output available locally: {audit['reproducibility']['execution_log_available_locally']} / {audit['reproducibility']['kaggle_output_available_locally']}
- Local full reproduction feasible: {audit['reproducibility']['local_full_reproduction_feasible']}
- Blockers:
"""
    for b in audit["reproducibility"]["blockers"]:
        md += f"  - {b}\n"

    md += f"""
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

- **Verdict:** `{v['label']}`
- **Deserves future competition submission now?** `{v['deserves_future_submission']}`
- Rationale: {v['rationale_short']}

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
"""
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(md, encoding="utf-8")

    print(json.dumps({
        "verdict": v["label"],
        "kernel": c["kernel_ref"],
        "notebook_sha256": c["notebook_sha256"],
        "metadata_sha256": c["metadata_sha256"],
        "train_rows": d["train_rows"],
        "test_rows": d["test_rows"],
        "train_studytype_counts": d["train_studytype_counts"],
        "test_studytype_counts": d["test_studytype_counts"],
        "overlap": d["train_test_id_overlap"],
        "local_full_reproduction_feasible": audit["reproducibility"]["local_full_reproduction_feasible"],
        "out_json": str(OUT_JSON),
        "out_md": str(OUT_MD),
    }, indent=2))


if __name__ == "__main__":
    main()
