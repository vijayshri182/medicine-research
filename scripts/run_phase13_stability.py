"""Phase 13: coefficient stability and penalizer sensitivity (local, no new algorithms)."""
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


def cox_cv_stability(bundle, cols, penalizer=2.0, n_splits=5, seed=42):
    X_raw = bundle["X_raw"][cols].copy()
    cols = list(X_raw.columns)
    cat_cols = [c for c in cols if c in bundle["cat_cols"]]
    splits = get_cv_splits(bundle["X_raw"], bundle["y_event"], bundle["groups"], n_splits, seed=seed)
    scores, coefs = [], []
    for tr, va in splits:
        Xtr, Xva = prepare_fold(X_raw, tr, va, cat_cols)
        dtr = Xtr.copy()
        dtr["PROGRESSDAY"] = bundle["y_time"][tr]
        dtr["PROGRESS"] = bundle["y_event"][tr]
        m = CoxPHFitter(penalizer=penalizer, l1_ratio=0.0)
        m.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        pred = m.predict_partial_hazard(Xva).values.ravel()
        scores.append(float(type2_only_c_index(bundle["y_time"][va].tolist(), bundle["y_event"][va].tolist(), pred.tolist())))
        coefs.append({k: float(v) for k, v in m.params_.to_dict().items()})

    stability = {}
    all_feats = sorted({k for d in coefs for k in d})
    for f in all_feats:
        vals = [d.get(f, np.nan) for d in coefs]
        vals = [v for v in vals if np.isfinite(v)]
        if not vals:
            continue
        signs = [1 if v > 0 else (-1 if v < 0 else 0) for v in vals]
        stability[f] = {
            "mean_coef": float(np.mean(vals)),
            "std_coef": float(np.std(vals)),
            "sign_consistency": float(max(signs.count(1), signs.count(-1)) / len(signs)),
            "n_folds": len(vals),
        }
    top = dict(sorted(stability.items(), key=lambda kv: abs(kv[1]["mean_coef"]), reverse=True)[:20])
    stable = {k: v for k, v in stability.items() if v["sign_consistency"] == 1.0}
    return {
        "penalizer": float(penalizer),
        "n_features_input": len(cols),
        "fold_scores": scores,
        "cv_mean": float(np.mean(scores)),
        "cv_std": float(np.std(scores)),
        "n_stable_sign_features": len(stable),
        "top_coefficients": top,
    }


def main():
    data_root = str(ROOT / "novartis-breastcancer")
    out_dir = ROOT / "artifacts" / "local" / "phase13"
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

    report = {
        "phase": "Phase 13 - stability and sensitivity",
        "git_commit_sha": get_sha(),
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "config": {"cv": "GroupKFold by USUBJID", "n_splits": 5, "seed": 42, "metric": "type2_only_c_index"},
        "n_train": int(len(base["train"])),
        "n_events": int(base["y_event"].sum()),
        "n_censored": int((1 - base["y_event"]).sum()),
        "excluded_features_count": len(EXCLUDED_FROM_PRIMARY),
        "primary_penalizer_sensitivity": {},
        "all_engineered_penalizer_sensitivity": {},
        "type1_validated": False,
        "leaderboard_submitted": False,
    }
    for pen in (1.0, 2.0, 5.0, 10.0):
        report["primary_penalizer_sensitivity"][str(pen)] = cox_cv_stability(base, base["feature_cols"], penalizer=pen)
        report["all_engineered_penalizer_sensitivity"][str(pen)] = cox_cv_stability(combined, all_cols, penalizer=pen)
        print("pen", pen, "primary", round(report["primary_penalizer_sensitivity"][str(pen)]["cv_mean"], 6),
              "all_eng", round(report["all_engineered_penalizer_sensitivity"][str(pen)]["cv_mean"], 6))

    path = out_dir / "stability_results.json"
    path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print("wrote", path)


if __name__ == "__main__":
    main()
