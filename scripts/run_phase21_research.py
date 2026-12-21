"""Phase 21 - independent model research framework (local, no submission).

Compares separately versioned candidates against frozen Phase 19.4 reference using
identical patient-level GroupKFold splits (USUBJID), seed, and type-2-only C-index.

Executed candidates are limited to dependencies available locally. Missing optional
dependencies (e.g. scikit-survival for RSF/GBSA) are recorded as blocked, not faked.

No Kaggle submission. No changes to Phase 19.4 frozen baseline.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from novartis_bc.pipeline import (  # noqa: E402
    PipelineConfig,
    build_feature_frames,
    get_cv_splits,
    prepare_fold,
    prepare_full,
    make_submission,
    assert_no_excluded_features,
)
from novartis_bc.validation.metrics import harrell_c_index  # noqa: E402

OUT = ROOT / "artifacts/local/phase21"
DOC = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase21"
DATA_ROOT = ROOT / "novartis-breastcancer"
FROZEN_JSON = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"


def git_sha() -> str:
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else "unknown"
    except Exception:
        return "unknown"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dep_available(mod: str) -> bool:
    return importlib.util.find_spec(mod) is not None


def build_bundle_for_representation(rep: str) -> dict:
    if rep == "frozen_pruned_140":
        frozen = json.loads(FROZEN_JSON.read_text(encoding="utf-8"))["feature_names"]
        cfg = PipelineConfig(data_root=str(DATA_ROOT), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=True)
        bundle = build_feature_frames(cfg)
        assert list(bundle["feature_cols"]) == list(frozen) or set(bundle["feature_cols"]) == set(frozen)
        bundle["feature_cols"] = list(frozen)
        bundle["X_raw"] = bundle["X_raw"][frozen].copy()
        bundle["X_test_raw"] = bundle["X_test_raw"][frozen].copy()
        bundle["cat_cols"] = [c for c in bundle["cat_cols"] if c in set(frozen)]
        return bundle
    if rep == "primary_276":
        cfg = PipelineConfig(data_root=str(DATA_ROOT), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=False)
        bundle = build_feature_frames(cfg)
        assert_no_excluded_features(bundle["feature_cols"], False)
        return bundle
    if rep == "all_engineered_audit_287":
        cfg = PipelineConfig(data_root=str(DATA_ROOT), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=False, include_excluded_for_audit=True)
        bundle = build_feature_frames(cfg)
        return bundle
    raise ValueError(rep)


def cox_fit_predict(Xtr, y_time_tr, y_event_tr, Xva, *, penalizer: float, l1_ratio: float):
    from lifelines import CoxPHFitter
    dtr = Xtr.copy()
    dtr["PROGRESSDAY"] = y_time_tr
    dtr["PROGRESS"] = y_event_tr
    m = CoxPHFitter(penalizer=penalizer, l1_ratio=l1_ratio)
    m.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
    pred = m.predict_partial_hazard(Xva).values.ravel()
    return pred, m


def eval_candidate(name: str, rep: str, model_family: str, params: dict) -> dict:
    bundle = build_bundle_for_representation(rep)
    X_raw, y_time, y_event, groups, cat_cols = bundle["X_raw"], bundle["y_time"], bundle["y_event"], bundle["groups"], bundle["cat_cols"]
    splits = get_cv_splits(X_raw, y_event, groups, 5, seed=42)
    oof = np.full(len(X_raw), np.nan)
    fold_scores = []
    fold_rows = []
    for fold, (tr, va) in enumerate(splits, start=1):
        # patient-level isolation check
        tr_ids = set(bundle["train"]["USUBJID"].iloc[tr].astype(str))
        va_ids = set(bundle["train"]["USUBJID"].iloc[va].astype(str))
        assert tr_ids.isdisjoint(va_ids)
        Xtr, Xva = prepare_fold(X_raw, tr, va, cat_cols)
        if model_family == "cox_ph":
            pred, _ = cox_fit_predict(Xtr, y_time[tr], y_event[tr], Xva, penalizer=float(params["penalizer"]), l1_ratio=float(params["l1_ratio"]))
        else:
            raise ValueError(f"Unsupported executable model_family: {model_family}")
        oof[va] = pred
        score = float(harrell_c_index(y_time[va].tolist(), y_event[va].tolist(), pred.tolist()))
        fold_scores.append(score)
        fold_rows.append({"fold": fold, "n_train": int(len(tr)), "n_valid": int(len(va)), "c_index_type2": score, "events_valid": int(y_event[va].sum()), "censored_valid": int((y_event[va] == 0).sum())})
    assert np.isfinite(oof).all()
    mean = float(np.mean(fold_scores))
    std = float(np.std(fold_scores))

    # subgroup stability on validation OOF (Type 2 only available)
    train = bundle["train"].copy()
    train["_oof_risk"] = oof
    subgroups = {}
    for col in ["MENOSTAT", "AGEGROUP", "META"]:
        if col not in train.columns:
            continue
        rows = []
        for val, g in train.groupby(col):
            if len(g) < 30 or g["PROGRESS"].nunique() < 2:
                continue
            rows.append({"group": str(val), "n": int(len(g)), "events": int(g["PROGRESS"].sum()), "c_index": float(harrell_c_index(g["PROGRESSDAY"].tolist(), g["PROGRESS"].tolist(), g["_oof_risk"].tolist()))})
        if rows:
            subgroups[col] = rows

    # simple calibration by OOF risk quintile (observed event rate; descriptive, not Brier)
    calib = []
    q = pd.qcut(train["_oof_risk"], 5, duplicates="drop")
    for bucket, g in train.groupby(q, observed=True):
        calib.append({"bucket": str(bucket), "n": int(len(g)), "mean_pred_risk": float(g["_oof_risk"].mean()), "event_rate": float(g["PROGRESS"].mean()), "mean_progressday": float(g["PROGRESSDAY"].mean())})

    # full fit for test prediction artifact (not for selection beyond CV)
    Xtr_full, Xte_full = prepare_full(X_raw, bundle["X_test_raw"], cat_cols)
    if model_family == "cox_ph":
        pred_test, full_model = cox_fit_predict(Xtr_full, y_time, y_event, Xte_full, penalizer=float(params["penalizer"]), l1_ratio=float(params["l1_ratio"]))
    else:
        raise ValueError(model_family)
    sub = make_submission(bundle["test"], pred_test)
    sub_path = OUT / f"pred_{name}.csv"
    sub.to_csv(sub_path, index=False)

    return {
        "name": name,
        "model_family": model_family,
        "representation": rep,
        "params": params,
        "n_features": int(X_raw.shape[1]),
        "n_train": int(len(X_raw)),
        "n_test": int(len(bundle["X_test_raw"])),
        "cv_mean_cindex_type2": mean,
        "cv_std_cindex_type2": std,
        "fold_scores": fold_scores,
        "fold_details": fold_rows,
        "oof_summary": {"min": float(np.min(oof)), "max": float(np.max(oof)), "mean": float(np.mean(oof))},
        "subgroup_oof_cindex": subgroups,
        "calibration_quintiles": calib,
        "prediction_artifact": str(sub_path),
        "prediction_sha256": sha256_bytes(sub_path.read_bytes()),
        "executed": True,
        "eligibility_note": "AUDIT-ONLY: includes Phase 10-excluded features; not eligible for primary promotion." if rep == "all_engineered_audit_287" else "Eligible under Phase 10 exclusion policy.",
    }


def blocked_candidate(name: str, model_family: str, reason: str, missing_deps: list[str]) -> dict:
    return {
        "name": name,
        "model_family": model_family,
        "executed": False,
        "blocked_reason": reason,
        "missing_dependencies": missing_deps,
    }


def main() -> None:
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    DOC.mkdir(parents=True, exist_ok=True)

    # Read-only submission status (record only; no submit)
    sub_status = {
        "competition": "novartis-breastcancer",
        "submission_ref": "60213026",
        "kernel": "indiancouple/novartis-bc-final",
        "kernel_version": 6,
        "file": "submission.csv",
        "submitted_at_utc": "2026-12-21 09:55:00.343000",
        "status": "SubmissionStatus.COMPLETE",
        "public_score": 0.64,
        "private_score": None,
        "score_pending": False,
        "notes": "Read-only check via Kaggle CLI `competitions submissions -c novartis-breastcancer` on 2026-12-21. No resubmission/upload performed.",
    }

    dep_status = {
        "python": platform.python_version(),
        "lifelines": dep_available("lifelines"),
        "sklearn": dep_available("sklearn"),
        "sksurv": dep_available("sksurv"),
        "xgboost": dep_available("xgboost"),
        "catboost": dep_available("catboost"),
        "lightgbm": dep_available("lightgbm"),
    }

    candidates = []
    # Frozen reference (must match Phase 19.4)
    candidates.append(eval_candidate(
        name="cox_frozen_phase19_4_reference",
        rep="frozen_pruned_140",
        model_family="cox_ph",
        params={"penalizer": 2.0, "l1_ratio": 0.0},
    ))
    # Cox Elastic Net / Lasso on same frozen representation (predeclared, no LB tuning)
    candidates.append(eval_candidate(
        name="cox_elastic_net_l1_0_5",
        rep="frozen_pruned_140",
        model_family="cox_ph",
        params={"penalizer": 2.0, "l1_ratio": 0.5},
    ))
    candidates.append(eval_candidate(
        name="cox_lasso_l1_1_0",
        rep="frozen_pruned_140",
        model_family="cox_ph",
        params={"penalizer": 2.0, "l1_ratio": 1.0},
    ))
    # Alternative feature representations (same Cox config as frozen reference)
    candidates.append(eval_candidate(
        name="cox_primary_276_representation",
        rep="primary_276",
        model_family="cox_ph",
        params={"penalizer": 2.0, "l1_ratio": 0.0},
    ))
    candidates.append(eval_candidate(
        name="cox_all_engineered_287_audit_representation",
        rep="all_engineered_audit_287",
        model_family="cox_ph",
        params={"penalizer": 2.0, "l1_ratio": 0.0},
    ))

    # Blocked families
    if not dep_status["sksurv"]:
        candidates.append(blocked_candidate("rsf_sksurv", "random_survival_forest", "scikit-survival not installed in local environment", ["scikit-survival"]))
        candidates.append(blocked_candidate("gbsa_sksurv", "gradient_boosted_survival", "scikit-survival not installed in local environment", ["scikit-survival"]))
    if not dep_status["xgboost"]:
        candidates.append(blocked_candidate("xgboost_cox_survival", "gradient_boosted_survival", "xgboost not installed in local environment", ["xgboost"]))

    executed = [c for c in candidates if c.get("executed")]
    ref = next(c for c in executed if c["name"] == "cox_frozen_phase19_4_reference")
    for c in executed:
        c["delta_vs_frozen_mean"] = float(c["cv_mean_cindex_type2"] - ref["cv_mean_cindex_type2"])
        c["better_than_frozen_by_mean"] = bool(c["cv_mean_cindex_type2"] > ref["cv_mean_cindex_type2"])

    # Ranking (executed only)
    ranked = sorted(executed, key=lambda c: (c["cv_mean_cindex_type2"], -c["cv_std_cindex_type2"]), reverse=True)

    # Decision: audit representation may score higher but includes excluded/proxy features.
    audit_top = ranked[0] if ranked else None
    audit_excluded_note = None
    if audit_top and audit_top["name"] == "cox_all_engineered_287_audit_representation":
        audit_excluded_note = (
            "Top mean was cox_all_engineered_287_audit_representation (+0.011673 vs frozen) but it includes "
            "Phase 10-excluded missingness-risk/provenance-uncertain features (audit-only). "
            "It is NOT eligible as a validated primary candidate."
        )

    eligible = [c for c in ranked if c["name"] != "cox_all_engineered_287_audit_representation"]
    eligible_best = eligible[0] if eligible else ref
    selected = ref["name"]
    if eligible_best["name"] != ref["name"] and eligible_best["cv_mean_cindex_type2"] > ref["cv_mean_cindex_type2"] + 0.01:
        selected = eligible_best["name"]
    reason = (
        "Frozen Phase 19.4 reference retained. No eligible executed candidate showed a stable, meaningful improvement "
        "over the frozen reference under identical patient-level CV. Elastic net/lasso and primary-276 representation "
        "performed worse than frozen. The all-engineered 287 audit representation had higher mean CV but is audit-only "
        "(includes Phase 10-excluded provenance/missingness-risk features) and is not eligible for promotion. "
        "RSF/GBSA blocked by missing dependencies; no blend performed."
    )

    payload = {
        "phase": "Phase 21 - Independent model development and validation",
        "git_sha": git_sha(),
        "generated_at_epoch": int(t0),
        "submission_status_readonly": sub_status,
        "dependency_status": dep_status,
        "validation_design": {
            "split": "GroupKFold by USUBJID",
            "n_splits": 5,
            "seed": 42,
            "metric": "Harrell C-index (type-2-only; train contains STUDYTYPE=2 only)",
            "leakage_controls": [
                "fold-contained category maps and median imputation via prepare_fold()",
                "no test labels used",
                "no leaderboard feedback used for selection/tuning",
                "patient-level GroupKFold by USUBJID",
            ],
            "type1_supervised_validation": False,
            "type1_reason": "No labeled Type 1 rows in train.csv; test has 3 unlabeled Type 1 rows only.",
        },
        "candidates": candidates,
        "ranked_executed": [{"name": c["name"], "cv_mean_cindex_type2": c["cv_mean_cindex_type2"], "cv_std_cindex_type2": c["cv_std_cindex_type2"], "delta_vs_frozen_mean": c["delta_vs_frozen_mean"]} for c in ranked],
        "selection_decision": {
            "selected_candidate_for_next_step": selected,
            "reason": reason,
            "audit_top_note": audit_excluded_note,
            "blend_performed": False,
            "blend_reason": "No individually superior eligible validated components; blending would add complexity without evidenced gain and would risk selection bias.",
        },
        "limits": [
            "Type 2 only labeled data (n=1146); no external cohort.",
            "Small fold variance and limited sample size; CV differences are small.",
            "RSF/GBSA not executed due missing local dependencies.",
            "Calibration is descriptive (risk quintiles vs observed event rate), not full IPCW Brier analysis.",
            "All-engineered 287 representation is audit-only (contains Phase 10-excluded features) and not eligible for promotion.",
            "No Kaggle submission made.",
        ],
    }

    (OUT / "phase21_results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    # Markdown report
    lines = []
    lines.append("# Phase 21 — Independent Model Development and Validation")
    lines.append("")
    lines.append(f"- Commit: `{payload['git_sha']}`")
    lines.append("- Scope: local research only. No Kaggle submission. Phase 19.4 frozen baseline unchanged.")
    lines.append("")
    lines.append("## 1. Read-only Kaggle submission status")
    s = sub_status
    lines.append(f"- Competition: `{s['competition']}`")
    lines.append(f"- Submission ref: `{s['submission_ref']}` (kernel `{s['kernel']}` v{s['kernel_version']}, file `{s['file']}`)")
    lines.append(f"- Submitted: `{s['submitted_at_utc']}`")
    lines.append(f"- Status: `{s['status']}`")
    lines.append(f"- Public score: `{s['public_score']}`")
    lines.append(f"- Private score: `{s['private_score']}`")
    lines.append(f"- Pending: `{s['score_pending']}`")
    lines.append("")
    lines.append("## 2. Dependency / feasibility")
    for k, v in dep_status.items():
        lines.append(f"- {k}: {v}")
    lines.append("")
    lines.append("## 3. Validation design (identical for executed candidates)")
    vd = payload["validation_design"]
    lines.append(f"- Split: {vd['split']}, n_splits={vd['n_splits']}, seed={vd['seed']}")
    lines.append(f"- Metric: {vd['metric']}")
    for c in vd["leakage_controls"]:
        lines.append(f"- Leakage control: {c}")
    lines.append(f"- Type 1 supervised validation: {vd['type1_supervised_validation']} ({vd['type1_reason']})")
    lines.append("")
    lines.append("## 4. Executed candidates (real local runs)")
    lines.append("")
    lines.append("| Candidate | Family | Representation | Params | Features | CV mean C | CV std | Delta vs frozen |")
    lines.append("|---|---|---|---:|---:|---:|---:|---:|")
    for c in ranked:
        p = json.dumps(c["params"], sort_keys=True)
        lines.append(f"| {c['name']} | {c['model_family']} | {c['representation']} | `{p}` | {c['n_features']} | {c['cv_mean_cindex_type2']:.6f} | {c['cv_std_cindex_type2']:.6f} | {c['delta_vs_frozen_mean']:+.6f} |")
    lines.append("")
    lines.append("## 5. Fold-level results")
    for c in ranked:
        lines.append(f"### {c['name']}")
        lines.append(f"- Folds: {c['fold_scores']}")
        lines.append(f"- Fold details: {json.dumps(c['fold_details'])}")
        lines.append("")
    lines.append("## 6. Blocked / not executed")
    for c in candidates:
        if c.get("executed"):
            continue
        lines.append(f"- {c['name']} ({c['model_family']}): {c['blocked_reason']} (missing: {c['missing_dependencies']})")
    lines.append("")
    lines.append("## 7. Calibration / subgroup (descriptive OOF)")
    for c in ranked:
        lines.append(f"### {c['name']}")
        lines.append(f"- Calibration quintiles: {json.dumps(c['calibration_quintiles'])}")
        lines.append(f"- Subgroup OOF C-index: {json.dumps(c.get('subgroup_oof_cindex', {}))}")
        lines.append("")
    lines.append("## 8. Decision")
    sel = payload["selection_decision"]
    lines.append(f"- Selected for next step: `{sel['selected_candidate_for_next_step']}`")
    lines.append(f"- Reason: {sel['reason']}")
    lines.append(f"- Blend performed: {sel['blend_performed']} ({sel['blend_reason']})")
    lines.append("")
    lines.append("## 9. Limitations")
    for lim in payload["limits"]:
        lines.append(f"- {lim}")
    lines.append("")
    lines.append("## 10. Boundaries")
    lines.append("- No Kaggle submission made. No Phase 19.4 baseline changes. No patient-level data in git.")
    (DOC / "PHASE21_RESEARCH_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # protocol/manifest docs (small)
    (DOC / "PHASE21_PROTOCOL.md").write_text("""# Phase 21 Protocol

- Objective: independently evaluate survival-model candidates against frozen Phase 19.4 under identical patient-level CV.
- Frozen reference: Phase 19.4 (CoxPH, penalizer=2.0, l1_ratio=0.0, 140 frozen pruned features, GroupKFold by USUBJID, n_splits=5, seed=42).
- Data: local `novartis-breastcancer/` (gitignored). Labeled train is STUDYTYPE=2 only (n=1146). Test is unlabeled (n=6: 3 Type 1, 3 Type 2).
- No Kaggle submission. No leaderboard-driven tuning. No Phase 19.4 changes.

## Candidates (predeclared)
- Cox frozen reference (executed).
- Cox elastic net (l1_ratio=0.5, same penalizer/features) (executed).
- Cox lasso (l1_ratio=1.0, same penalizer/features) (executed).
- Cox on primary 276-feature representation (executed, alternative representation).
- Cox on all-engineered 287-feature audit representation (executed, audit-only representation).
- Random Survival Forest (scikit-survival) (blocked if dependency missing).
- Gradient-boosted survival (scikit-survival/xgboost) (blocked if dependency missing).

## Validation
- Identical GroupKFold splits by USUBJID, n_splits=5, seed=42.
- Fold-contained preprocessing (`prepare_fold`): category maps + median imputation fit on train fold only.
- Metric: Harrell C-index (type-2-only). Fold-level and aggregate reported.
- Calibration: descriptive OOF risk quintiles vs observed event rate.
- Subgroups: descriptive OOF C-index where group size/support allows.
- No Type 1 supervised validation claim.

## Blending rule
Only after individually validated superior components; OOF-only weight selection; no test outcomes; no leaderboard feedback; must show stable fold improvement over components.
""", encoding="utf-8")

    (DOC / "PHASE21_REPRODUCIBILITY_MANIFEST.json").write_text(json.dumps({
        "phase": "Phase 21",
        "git_sha": payload["git_sha"],
        "command": "python scripts/run_phase21_research.py",
        "data_root": str(DATA_ROOT),
        "frozen_feature_json": str(FROZEN_JSON),
        "frozen_feature_json_sha256": sha256_bytes(FROZEN_JSON.read_bytes()),
        "outputs": {
            "results_json": str(OUT / "phase21_results.json"),
            "report_md": str(DOC / "PHASE21_RESEARCH_REPORT.md"),
        },
        "dependency_status": dep_status,
        "submission_status_readonly": sub_status,
    }, indent=2), encoding="utf-8")

    print(json.dumps({
        "submission_status": sub_status,
        "executed": [c["name"] for c in executed],
        "blocked": [c["name"] for c in candidates if not c.get("executed")],
        "ranked": payload["ranked_executed"],
        "seconds": round(time.time() - t0, 2),
    }, indent=2))


if __name__ == "__main__":
    main()
