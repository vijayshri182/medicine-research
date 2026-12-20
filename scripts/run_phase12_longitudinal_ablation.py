"""Phase 12: Day-99 longitudinal/condition feature ablation vs primary baseline.

Local only. No Kaggle. No submission. No new algorithms. Uses identical GroupKFold.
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


def cox_cv(bundle, cols, n_splits=5, seed=42):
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
        m = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
        m.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        pred = m.predict_partial_hazard(Xva).values.ravel()
        scores.append(float(type2_only_c_index(bundle["y_time"][va].tolist(), bundle["y_event"][va].tolist(), pred.tolist())))
    return {"n_features": len(cols), "fold_scores": scores, "cv_mean": float(np.mean(scores)), "cv_std": float(np.std(scores))}


def main():
    data_root = str(ROOT / "novartis-breastcancer")
    out_dir = ROOT / "artifacts" / "local" / "phase12"
    out_dir.mkdir(parents=True, exist_ok=True)

    base_cfg = PipelineConfig(data_root=data_root, mode="baseline", n_splits=5, seed=42)
    final_cfg = PipelineConfig(data_root=data_root, mode="final", n_splits=5, seed=42)
    base = build_feature_frames(base_cfg)
    final = build_feature_frames(final_cfg)
    for b in (base, final):
        assert_no_excluded_features(b["feature_cols"], include_excluded_for_audit=False)

    # combine: baseline raw columns (primary) + engineered columns from final (primary-safe)
    combined = final.copy()
    for c in base["feature_cols"]:
        if c not in combined["X_raw"].columns:
            combined["X_raw"][c] = base["X_raw"][c]
            combined["X_test_raw"][c] = base["X_test_raw"][c]
    combined["cat_cols"] = [
        c for c in combined["X_raw"].columns
        if not np.issubdtype(combined["X_raw"][c].dtype, np.number)
    ]

    engineered = [c for c in final["feature_cols"] if c not in base["feature_cols"]]
    eco = [c for c in engineered if c.startswith("ecog_")]
    vs = [c for c in engineered if c.startswith("vs_")]
    qs = [c for c in engineered if c.startswith("qs1") or c.startswith("qs2")]
    ecg = [c for c in engineered if c.startswith("ecg_")]

    experiments = {}
    experiments["primary_baseline"] = cox_cv(base, base["feature_cols"])
    experiments["primary_plus_ecog"] = cox_cv(combined, list(dict.fromkeys(base["feature_cols"] + eco)))
    experiments["primary_plus_ecog_vs"] = cox_cv(combined, list(dict.fromkeys(base["feature_cols"] + eco + vs)))
    experiments["primary_plus_ecog_vs_qs"] = cox_cv(combined, list(dict.fromkeys(base["feature_cols"] + eco + vs + qs)))
    experiments["primary_plus_all_engineered"] = cox_cv(combined, list(dict.fromkeys(base["feature_cols"] + engineered)))

    ref = experiments["primary_baseline"]["fold_scores"]
    for name, res in experiments.items():
        diffs = [a - b for a, b in zip(res["fold_scores"], ref)]
        res["paired_diff_vs_primary_baseline"] = {
            "per_fold": [float(x) for x in diffs],
            "mean_diff": float(np.mean(diffs)),
            "n_folds_better": int(sum(1 for x in diffs if x > 0)),
            "n_folds_worse": int(sum(1 for x in diffs if x < 0)),
        }

    report = {
        "phase": "Phase 12 - longitudinal/condition ablation vs primary baseline",
        "git_commit_sha": get_sha(),
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "config": {"cv": "GroupKFold by USUBJID", "n_splits": 5, "seed": 42, "model": "CoxPHFitter(penalizer=2.0,l1_ratio=0.0)", "metric": "type2_only_c_index"},
        "n_train": int(len(base["train"])),
        "n_events": int(base["y_event"].sum()),
        "n_censored": int((1 - base["y_event"]).sum()),
        "excluded_features_count": len(EXCLUDED_FROM_PRIMARY),
        "engineered_group_sizes": {"ecog": len(eco), "vs": len(vs), "qs": len(qs), "ecg": len(ecg)},
        "experiments": experiments,
        "type1_validated": False,
        "leaderboard_submitted": False,
    }
    path = out_dir / "longitudinal_ablation_results.json"
    path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print("wrote", path)
    for name, res in experiments.items():
        print(name, "n=", res["n_features"], "mean=", round(res["cv_mean"], 6), "std=", round(res["cv_std"], 6), "diff=", round(res["paired_diff_vs_primary_baseline"]["mean_diff"], 6))


if __name__ == "__main__":
    main()
