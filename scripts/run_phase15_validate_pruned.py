"""Phase 15: validate pruned challenger (reproducibility + penalizer sensitivity).

Local only. No Kaggle. No submission. No new algorithms.
"""
from __future__ import annotations
import json, subprocess, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from novartis_bc.pipeline import (
    PipelineConfig, build_feature_frames, get_cv_splits, prepare_fold,
    type2_only_c_index, assert_no_excluded_features, EXCLUDED_FROM_PRIMARY,
)
from lifelines import CoxPHFitter


def get_sha():
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else "unknown"
    except Exception:
        return "unknown"


def cox_cv(bundle, cols, penalizer=2.0, n_splits=5, seed=42):
    X_raw = bundle["X_raw"][cols].copy()
    cols = list(X_raw.columns)
    cat_cols = [c for c in cols if c in bundle["cat_cols"]]
    splits = get_cv_splits(bundle["X_raw"], bundle["y_event"], bundle["groups"], n_splits, seed=seed)
    scores = []
    for tr, va in splits:
        Xtr, Xva = prepare_fold(X_raw, tr, va, cat_cols)
        dtr = Xtr.copy()
        dtr["PROGRESSDAY"] = bundle["y_time"][tr]
        dtr["PROGRESS"] = bundle["y_event"][tr]
        m = CoxPHFitter(penalizer=penalizer, l1_ratio=0.0)
        m.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        pred = m.predict_partial_hazard(Xva).values.ravel()
        scores.append(float(type2_only_c_index(bundle["y_time"][va].tolist(), bundle["y_event"][va].tolist(), pred.tolist())))
    return {"n_features": len(cols), "penalizer": float(penalizer), "fold_scores": scores,
            "cv_mean": float(np.mean(scores)), "cv_std": float(np.std(scores))}


def main():
    data_root = str(ROOT / "novartis-breastcancer")
    out_dir = ROOT / "artifacts" / "local" / "phase15"
    out_dir.mkdir(parents=True, exist_ok=True)
    base_cfg = PipelineConfig(data_root=data_root, mode="baseline", n_splits=5, seed=42)
    final_cfg = PipelineConfig(data_root=data_root, mode="final", n_splits=5, seed=42)
    base = build_feature_frames(base_cfg)
    final = build_feature_frames(final_cfg)
    assert_no_excluded_features(base["feature_cols"], False)
    assert_no_excluded_features(final["feature_cols"], False)
    combined = final.copy()
    for c in base["feature_cols"]:
        if c not in combined["X_raw"].columns:
            combined["X_raw"][c] = base["X_raw"][c]
            combined["X_test_raw"][c] = base["X_test_raw"][c]
    combined["cat_cols"] = [c for c in combined["X_raw"].columns if not np.issubdtype(combined["X_raw"][c].dtype, np.number)]
    engineered = [c for c in final["feature_cols"] if c not in base["feature_cols"]]
    all_cols = list(dict.fromkeys(base["feature_cols"] + engineered))
    risk_prefixes = ("SAEHLG_", "SAESOC_", "CTCHLG_", "CTCSOC_", "MHHLG_", "MHSOC_", "CMATC_")
    pruned = [c for c in all_cols if not any(c.startswith(p) for p in risk_prefixes)]

    primary = cox_cv(base, base["feature_cols"])
    pruned1 = cox_cv(combined, pruned)
    pruned2 = cox_cv(combined, pruned)
    ref = primary["fold_scores"]
    diffs = [a - b for a, b in zip(pruned1["fold_scores"], ref)]
    paired = {"per_fold": [float(x) for x in diffs], "mean_diff": float(np.mean(diffs)),
              "n_folds_better": int(sum(1 for x in diffs if x > 0)),
              "n_folds_worse": int(sum(1 for x in diffs if x < 0))}

    sensitivity = {}
    for pen in (1.0, 2.0, 5.0, 10.0):
        sensitivity[str(pen)] = cox_cv(combined, pruned, penalizer=pen)

    report = {
        "phase": "Phase 15 - pruned challenger validation",
        "git_commit_sha": get_sha(),
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "config": {"cv": "GroupKFold by USUBJID", "n_splits": 5, "seed": 42, "metric": "type2_only_c_index"},
        "n_train": int(len(base["train"])),
        "n_events": int(base["y_event"].sum()),
        "n_censored": int((1 - base["y_event"]).sum()),
        "excluded_features_count": len(EXCLUDED_FROM_PRIMARY),
        "primary_baseline": primary,
        "pruned_run1": pruned1,
        "pruned_run2": pruned2,
        "reproducible": pruned1["fold_scores"] == pruned2["fold_scores"],
        "paired_diff_vs_primary": paired,
        "penalizer_sensitivity": sensitivity,
        "type1_validated": False,
        "leaderboard_submitted": False,
    }
    path = out_dir / "pruned_validation_results.json"
    path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print("wrote", path)
    print("primary", round(primary["cv_mean"], 6), "pruned", round(pruned1["cv_mean"], 6), "reproducible", report["reproducible"], "paired", round(paired["mean_diff"], 6))
    for pen, res in sensitivity.items():
        print("pen", pen, "mean", round(res["cv_mean"], 6), "std", round(res["cv_std"], 6))


if __name__ == "__main__":
    main()
