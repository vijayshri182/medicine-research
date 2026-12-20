"""Phase 11: establish primary-validated baseline (excluded proxies), reproducible.

Local only. No Kaggle. No submission. No new algorithms.
"""
from __future__ import annotations
import json, subprocess, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from novartis_bc.pipeline import (
    PipelineConfig,
    build_feature_frames,
    get_cv_splits,
    prepare_fold,
    type2_only_c_index,
    assert_no_excluded_features,
    EXCLUDED_FROM_PRIMARY,
)
from lifelines import CoxPHFitter


def get_sha():
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else "unknown"
    except Exception:
        return "unknown"


def cox_cv(bundle, config):
    X_raw, y_time, y_event, groups = bundle["X_raw"], bundle["y_time"], bundle["y_event"], bundle["groups"]
    cat_cols = bundle["cat_cols"]
    splits = get_cv_splits(X_raw, y_event, groups, config.n_splits, seed=config.seed)
    folds = []
    fold_meta = []
    for i, (tr, va) in enumerate(splits):
        Xtr, Xva = prepare_fold(X_raw, tr, va, cat_cols)
        dtr = Xtr.copy()
        dtr["PROGRESSDAY"] = y_time[tr]
        dtr["PROGRESS"] = y_event[tr]
        m = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
        m.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        pred = m.predict_partial_hazard(Xva).values.ravel()
        folds.append(float(type2_only_c_index(y_time[va].tolist(), y_event[va].tolist(), pred.tolist())))
        fold_meta.append({
            "fold": i,
            "n_train": int(len(tr)),
            "n_validation": int(len(va)),
            "validation_events": int(y_event[va].sum()),
            "validation_censored": int((1 - y_event[va]).sum()),
            "validation_event_rate": float(y_event[va].mean()),
        })
    return {
        "fold_scores": folds,
        "cv_mean": float(np.mean(folds)),
        "cv_std": float(np.std(folds)),
        "n_features_input": int(X_raw.shape[1]),
        "fold_meta": fold_meta,
    }


def main():
    data_root = str(ROOT / "novartis-breastcancer")
    out_dir = ROOT / "artifacts" / "local" / "phase11"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Primary validated: default config excludes all EXCLUDED_FROM_PRIMARY features.
    cfg = PipelineConfig(data_root=data_root, mode="baseline", n_splits=5, seed=42)
    bundle = build_feature_frames(cfg)
    assert_no_excluded_features(bundle["feature_cols"], include_excluded_for_audit=False)
    run1 = cox_cv(bundle, cfg)
    run2 = cox_cv(bundle, cfg)
    report = {
        "phase": "Phase 11 - primary validated baseline (proxies excluded)",
        "git_commit_sha": get_sha(),
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "config": {
            "cv": "GroupKFold by USUBJID",
            "n_splits": cfg.n_splits,
            "seed": cfg.seed,
            "model": "CoxPHFitter(penalizer=2.0,l1_ratio=0.0)",
            "metric": "type2_only_c_index (Harrell C)",
        },
        "n_train": int(len(bundle["train"])),
        "n_events": int(bundle["y_event"].sum()),
        "n_censored": int((1 - bundle["y_event"]).sum()),
        "excluded_feature_count": len(EXCLUDED_FROM_PRIMARY),
        "excluded_features": sorted(EXCLUDED_FROM_PRIMARY),
        "run1": run1,
        "run2": run2,
        "reproducible": run1["fold_scores"] == run2["fold_scores"],
        "type1_validated": False,
        "leaderboard_submitted": False,
    }
    path = out_dir / "primary_baseline_results.json"
    path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print("wrote", path)
    print("mean", round(run1["cv_mean"], 6), "std", round(run1["cv_std"], 6), "folds", [round(x, 6) for x in run1["fold_scores"]])
    print("reproducible", report["reproducible"])


if __name__ == "__main__":
    main()
