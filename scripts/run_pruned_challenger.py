"""Run the Phase 15 pruned challenger locally and validate a submission file.

Local only. No Kaggle. No leaderboard submission. The submission is a local artifact only.
"""
from __future__ import annotations
import json, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from novartis_bc.pipeline import (
    PipelineConfig, build_feature_frames, run_cox_cv, prepare_full,
    make_submission, save_experiment_record, assert_no_excluded_features,
    EXCLUDED_FROM_PRIMARY, PRUNED_CATEGORY_PREFIXES,
)
from novartis_bc.submission.validator import validate_submission
from lifelines import CoxPHFitter


def get_sha():
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else "unknown"
    except Exception:
        return "unknown"


def main():
    t0 = time.time()
    data_root = str(ROOT / "novartis-breastcancer")
    out_dir = ROOT / "artifacts" / "local" / "pruned_challenger"
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg = PipelineConfig(
        data_root=data_root, mode="final", n_splits=5, seed=42,
        prune_uncertain_categories=True,
    )
    bundle = build_feature_frames(cfg)
    assert_no_excluded_features(bundle["feature_cols"], False)
    assert not [c for c in bundle["feature_cols"] if any(c.startswith(p) for p in PRUNED_CATEGORY_PREFIXES)]

    cox = run_cox_cv(bundle, cfg)
    Xtr, Xte = prepare_full(bundle["X_raw"], bundle["X_test_raw"], bundle["cat_cols"])
    dfull = Xtr.copy()
    dfull["PROGRESSDAY"] = bundle["y_time"]
    dfull["PROGRESS"] = bundle["y_event"]
    mfull = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
    mfull.fit(dfull, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
    test_pred = mfull.predict_partial_hazard(Xte).values.ravel()
    sub = make_submission(bundle["test"], test_pred)
    sub_path = out_dir / "submission_pruned_challenger.csv"
    sub.to_csv(sub_path, index=False)
    val = validate_submission(str(sub_path), bundle["test"]["USUBJID"].astype(str).tolist())

    record = {
        "experiment_id": f"pruned-challenger-{int(t0)}",
        "git_commit_sha": get_sha(),
        "model": "cox_ph_pruned_challenger",
        "feature_variant": "final + prune_uncertain_categories",
        "n_features": len(bundle["feature_cols"]),
        "excluded_features_count": len(EXCLUDED_FROM_PRIMARY),
        "pruned_prefixes": list(PRUNED_CATEGORY_PREFIXES),
        "n_splits": cfg.n_splits,
        "seed": cfg.seed,
        "cv_mean": cox["cv_mean"],
        "cv_std": cox["cv_std"],
        "cv_fold_scores": cox["fold_scores"],
        "submission_path": str(sub_path),
        "submission_validation": val,
        "type2_only": True,
        "type1_validated": False,
        "leaderboard_submitted": False,
        "execution_seconds": round(time.time() - t0, 3),
    }
    save_experiment_record(record, out_dir)
    print(json.dumps({k: v for k, v in record.items() if k != "cv_fold_scores"}, indent=2))
    print("fold_scores", [round(x, 6) for x in record["cv_fold_scores"]])


if __name__ == "__main__":
    main()
