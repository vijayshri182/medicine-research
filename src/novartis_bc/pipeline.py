"""Shared local/Kaggle execution pipeline.

Source of truth for feature prep, CV, model training, evaluation, and submission.
Notebooks should import this module (packaged alongside) instead of duplicating logic.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from novartis_bc.features.engineering import build_patient_features
from novartis_bc.preprocessing import fit_category_maps, apply_category_maps, fit_imputer, apply_imputer
from novartis_bc.validation.metrics import harrell_c_index, type2_only_c_index
from novartis_bc.submission.validator import validate_submission

TARGETS = ["PROGRESS", "PROGRESSDAY"]
IDCOL = "USUBJID"
UNVERIFIED = {"SAECOUNT", "CTCCOUNT", "AEACNRIB", "MHCOUNT", "CMCOUNT"}

# Phase 14: provenance/timing-uncertain sparse category blocks, pruned from challenger.
PRUNED_CATEGORY_PREFIXES = (
    "SAEHLG_", "SAESOC_", "CTCHLG_", "CTCSOC_",
    "MHHLG_", "MHSOC_", "CMATC_",
)

# Phase 10: excluded from primary validated feature set.
# - UNVERIFIED: post-baseline-prone counts (timing not provable).
# - MISSINGNESS_RISK_PROXIES: baseline-table fields with missingness/provenance risk;
#   missingness association observed (see Phase 10 audit). Temporal provenance not
#   independently provable from package; excluded from primary validated pipeline.
# METALOC1-6 have no missingness but remain in the audited proxy set (provenance not
# independently verifiable) and are excluded from primary until confirmed.
MISSINGNESS_RISK_PROXIES = {
    "HISTGRAD",
    "RECSTATUS1", "RECSTATUS2", "RECSTATUS3",
    "META",
    "METALOC1", "METALOC2", "METALOC3", "METALOC4", "METALOC5", "METALOC6",
}
EXCLUDED_FROM_PRIMARY = set(UNVERIFIED) | set(MISSINGNESS_RISK_PROXIES)


@dataclass
class PipelineConfig:
    data_root: str
    out_dir: str = "artifacts/local"
    n_splits: int = 5
    seed: int = 42
    mode: str = "baseline"  # baseline|final
    max_estimators: int = 200  # resource-aware default
    # Primary validated pipeline excludes temporally uncertain/missingness-risk features.
    # Set include_excluded_for_audit=True ONLY for explicit audit comparisons.
    include_excluded_for_audit: bool = False
    # Phase 15 best reproducible challenger: prune timing-uncertain sparse category blocks.
    prune_uncertain_categories: bool = False


def _ensure_dir(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p


def load_tables(data_root: str) -> Tuple[pd.DataFrame, pd.DataFrame]:
    train = pd.read_csv(os.path.join(data_root, "train.csv"))
    test = pd.read_csv(os.path.join(data_root, "test.csv"))
    return train, test


def get_excluded_features(include_excluded_for_audit: bool = False) -> set[str]:
    """Return the feature exclusion set for the given mode."""
    if include_excluded_for_audit:
        return set(UNVERIFIED)
    return set(EXCLUDED_FROM_PRIMARY)


def assert_no_excluded_features(feature_cols: List[str], include_excluded_for_audit: bool = False) -> None:
    """Fail if excluded features are present in a primary feature set."""
    excluded = get_excluded_features(include_excluded_for_audit=include_excluded_for_audit)
    bad = sorted([c for c in feature_cols if c in excluded])
    if bad:
        raise ValueError(f"Excluded features present in primary feature set: {bad}")


def prune_uncertain_category_features(cols: List[str]) -> List[str]:
    """Remove sparse AE/CTC/MH/CM category blocks from a feature list."""
    return [c for c in cols if not any(c.startswith(prefix) for prefix in PRUNED_CATEGORY_PREFIXES)]


def build_feature_frames(config: PipelineConfig) -> Dict[str, Any]:
    train, test = load_tables(config.data_root)
    if config.mode == "baseline":
        train_fe = train.copy()
        test_fe = test.copy()
    else:
        train_rows = build_patient_features(config.data_root, "train")
        test_rows = build_patient_features(config.data_root, "test")
        train_fe = pd.DataFrame(train_rows)
        test_fe = pd.DataFrame(test_rows)
        # ensure IDs/targets align
        for col in TARGETS:
            if col not in train_fe.columns and col in train.columns:
                train_fe[col] = train[col].values
        if IDCOL not in train_fe.columns:
            train_fe[IDCOL] = train[IDCOL].values
        if IDCOL not in test_fe.columns:
            test_fe[IDCOL] = test[IDCOL].values

    feature_cols = [c for c in train_fe.columns if c not in TARGETS + [IDCOL] and c in test_fe.columns]
    excluded = get_excluded_features(config.include_excluded_for_audit)
    feature_cols = [c for c in feature_cols if c not in excluded]
    # drop columns that are entirely missing
    keep = []
    for c in feature_cols:
        if train_fe[c].notna().any() or test_fe[c].notna().any():
            keep.append(c)
    if config.prune_uncertain_categories:
        feature_cols = prune_uncertain_category_features(feature_cols)
    # Guard: primary pipeline must not silently contain excluded features.
    assert_no_excluded_features(feature_cols, include_excluded_for_audit=config.include_excluded_for_audit)

    X_raw = _normalize_dtypes(train_fe[feature_cols].copy())
    X_test_raw = _normalize_dtypes(test_fe[feature_cols].copy())
    y_time = train["PROGRESSDAY"].values.astype(float)
    y_event = train["PROGRESS"].values.astype(int)
    groups = train[IDCOL].values
    cat_cols = [c for c in feature_cols if not pd.api.types.is_numeric_dtype(X_raw[c])]
    return {
        "train": train,
        "test": test,
        "train_fe": train_fe,
        "test_fe": test_fe,
        "X_raw": X_raw,
        "X_test_raw": X_test_raw,
        "y_time": y_time,
        "y_event": y_event,
        "groups": groups,
        "cat_cols": cat_cols,
        "feature_cols": feature_cols,
    }


def _normalize_dtypes(df: pd.DataFrame) -> pd.DataFrame:
    """Coerce object columns to numeric when values are numeric-like.

    Keeps truly categorical/text columns as object. This prevents the same column
    from being treated as numeric in baseline mode and categorical in engineered
    mode due to DataFrame construction dtype drift.
    """
    out = df.copy()
    for c in out.columns:
        if pd.api.types.is_numeric_dtype(out[c]):
            continue
        # try numeric conversion; keep as object only if many non-numeric non-missing values
        converted = pd.to_numeric(out[c], errors="coerce")
        orig_non_missing = out[c].notna() & ~out[c].astype(str).str.strip().isin(["", "nan", "None", "NaN", "<NA>"])
        conv_non_missing = converted.notna()
        # if conversion preserves all non-missing values, treat as numeric
        if orig_non_missing.sum() == 0 or conv_non_missing.sum() == orig_non_missing.sum():
            out[c] = converted
    return out


def _to_cat_df(df: pd.DataFrame, cat_cols: List[str]) -> pd.DataFrame:
    out = df.copy()
    for c in cat_cols:
        out[c] = out[c].astype("string").fillna("__MISSING__")
    for c in out.columns:
        if c not in cat_cols:
            out[c] = pd.to_numeric(out[c], errors="coerce")
    return out


def _drop_low_variance(Xtr: pd.DataFrame, Xva: pd.DataFrame, min_var: float = 1e-8):
    nunique = Xtr.nunique(dropna=False)
    keep = nunique[nunique > 1].index
    Xtr = Xtr[keep]
    Xva = Xva[[c for c in keep if c in Xva.columns]]
    # also drop near-zero variance
    var = Xtr.var(numeric_only=True)
    low = set(var[var <= min_var].index)
    if low:
        Xtr = Xtr.drop(columns=[c for c in Xtr.columns if c in low])
        Xva = Xva.drop(columns=[c for c in Xva.columns if c in low])
    return Xtr, Xva


def prepare_fold(X_raw: pd.DataFrame, tr_idx, va_idx, cat_cols: List[str]):
    Xtr = _to_cat_df(X_raw.iloc[tr_idx].copy(), cat_cols)
    Xva = _to_cat_df(X_raw.iloc[va_idx].copy(), cat_cols)
    maps = fit_category_maps(Xtr, cat_cols)
    Xtr = apply_category_maps(Xtr, maps)
    Xva = apply_category_maps(Xva, maps)
    med = fit_imputer(Xtr)
    Xtr = apply_imputer(Xtr, med)
    Xva = apply_imputer(Xva, med)
    Xtr = Xtr.fillna(0)
    Xva = Xva.fillna(0)
    Xtr, Xva = _drop_low_variance(Xtr, Xva)
    # align columns
    Xva = Xva.reindex(columns=Xtr.columns, fill_value=0)
    return Xtr, Xva


def prepare_full(X_raw: pd.DataFrame, X_test_raw: pd.DataFrame, cat_cols: List[str]):
    Xtr = _to_cat_df(X_raw.copy(), cat_cols)
    Xte = _to_cat_df(X_test_raw.copy(), cat_cols)
    maps = fit_category_maps(Xtr, cat_cols)
    Xtr = apply_category_maps(Xtr, maps)
    Xte = apply_category_maps(Xte, maps)
    med = fit_imputer(Xtr)
    Xtr = apply_imputer(Xtr, med)
    Xte = apply_imputer(Xte, med)
    Xtr = Xtr.fillna(0)
    Xte = Xte.fillna(0)
    nunique = Xtr.nunique(dropna=False)
    keep = nunique[nunique > 1].index
    Xtr = Xtr[keep]
    var = Xtr.var(numeric_only=True)
    low = set(var[var <= 1e-8].index)
    if low:
        Xtr = Xtr.drop(columns=[c for c in Xtr.columns if c in low])
    Xte = Xte.reindex(columns=Xtr.columns, fill_value=0)
    return Xtr, Xte


def get_cv_splits(X_raw, y_event, groups, n_splits: int, seed: int = 42):
    from sklearn.model_selection import GroupKFold
    # Group by patient ID to prevent leakage. Each row is a patient, but use groups explicitly.
    n_splits = min(n_splits, max(2, len(np.unique(groups))))
    gkf = GroupKFold(n_splits=n_splits)
    return list(gkf.split(X_raw, y_event, groups=groups))


def run_cox_cv(bundle: Dict[str, Any], config: PipelineConfig) -> Dict[str, Any]:
    from lifelines import CoxPHFitter
    X_raw, y_time, y_event, groups, cat_cols = bundle["X_raw"], bundle["y_time"], bundle["y_event"], bundle["groups"], bundle["cat_cols"]
    splits = get_cv_splits(X_raw, y_event, groups, config.n_splits, seed=config.seed)
    oof = np.zeros(len(X_raw))
    fold_scores = []
    for tr, va in splits:
        Xtr, Xva = prepare_fold(X_raw, tr, va, cat_cols)
        dtr = Xtr.copy()
        dtr["PROGRESSDAY"] = y_time[tr]
        dtr["PROGRESS"] = y_event[tr]
        m = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
        m.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        pred = m.predict_partial_hazard(Xva).values.ravel()
        oof[va] = pred
        fold_scores.append(float(type2_only_c_index(y_time[va].tolist(), y_event[va].tolist(), pred.tolist())))
    # full fit
    Xtr_full, Xte_full = prepare_full(X_raw, bundle["X_test_raw"], cat_cols)
    dfull = Xtr_full.copy()
    dfull["PROGRESSDAY"] = y_time
    dfull["PROGRESS"] = y_event
    mfull = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
    mfull.fit(dfull, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
    test_pred = mfull.predict_partial_hazard(Xte_full).values.ravel()
    return {
        "name": "cox_ph",
        "oof": oof,
        "test_pred": test_pred,
        "fold_scores": fold_scores,
        "cv_mean": float(np.mean(fold_scores)),
        "cv_std": float(np.std(fold_scores)),
        "n_features": X_raw.shape[1],
    }


def run_frozen_candidate(data_root, out_dir, frozen_feature_names) -> Dict[str, Any]:
    """Run the frozen Cox-only Phase 19 candidate and validate a local submission.

    No model selection and no HGB challenger. The frozen feature list is required and
    must match the built feature columns exactly, in order.
    """
    from lifelines import CoxPHFitter

    output_dir = _ensure_dir(Path(out_dir))
    cfg = PipelineConfig(
        data_root=str(data_root), out_dir=str(out_dir), n_splits=5, seed=42,
        mode="final", prune_uncertain_categories=True,
    )
    bundle = build_feature_frames(cfg)
    assert_no_excluded_features(bundle["feature_cols"], False)
    remaining_pruned = [
        c for c in bundle["feature_cols"]
        if any(c.startswith(prefix) for prefix in PRUNED_CATEGORY_PREFIXES)
    ]
    assert not remaining_pruned, f"Pruned category features present: {remaining_pruned}"

    assert isinstance(frozen_feature_names, (list, tuple)), "Frozen feature list is required"
    frozen_names = list(frozen_feature_names)
    assert len(frozen_names) == 140
    assert len(set(frozen_names)) == 140, "Frozen feature list contains duplicates"
    assert all(isinstance(name, str) for name in frozen_names), "Frozen feature names must be strings"
    assert set(bundle["feature_cols"]) == set(frozen_names), (
        "Frozen feature set does not match built feature columns"
    )
    assert len(bundle["feature_cols"]) == 140
    # Enforce canonical frozen order (authoritative JSON) for deterministic execution.
    bundle["feature_cols"] = frozen_names
    bundle["X_raw"] = bundle["X_raw"][frozen_names].copy()
    bundle["X_test_raw"] = bundle["X_test_raw"][frozen_names].copy()
    bundle["cat_cols"] = [c for c in bundle["cat_cols"] if c in set(frozen_names)]
    assert list(bundle["feature_cols"]) == list(frozen_feature_names)
    frozen_feature_match = True

    cox = run_cox_cv(bundle, cfg)
    Xtr, Xte = prepare_full(bundle["X_raw"], bundle["X_test_raw"], bundle["cat_cols"])
    dfull = Xtr.copy()
    dfull["PROGRESSDAY"] = bundle["y_time"]
    dfull["PROGRESS"] = bundle["y_event"]
    mfull = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
    mfull.fit(dfull, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
    test_pred = mfull.predict_partial_hazard(Xte).values.ravel()

    sub = make_submission(bundle["test"], test_pred)
    sub_path = output_dir / "submission.csv"
    sub.to_csv(sub_path, index=False)
    val = validate_submission(
        str(sub_path), bundle["test"]["USUBJID"].astype(str).tolist()
    )

    return {
        "model": "cox_ph",
        "feature_variant": "final + prune_uncertain_categories",
        "n_features": int(len(bundle["feature_cols"])),
        "penalizer": 2.0,
        "l1_ratio": 0.0,
        "n_splits": 5,
        "seed": 42,
        "cv_mean": cox["cv_mean"],
        "cv_std": cox["cv_std"],
        "fold_scores": cox["fold_scores"],
        "risk_direction": "higher_prediction_higher_risk",
        "submission_path": str(sub_path),
        "submission_validation": val,
        "frozen_feature_match": frozen_feature_match,
        "type2_only": True,
        "type1_validated": False,
        "leaderboard_submitted": False,
    }


def run_gb_cv(bundle: Dict[str, Any], config: PipelineConfig) -> Dict[str, Any]:
    from sklearn.ensemble import HistGradientBoostingRegressor
    X_raw, y_time, y_event, groups, cat_cols = bundle["X_raw"], bundle["y_time"], bundle["y_event"], bundle["groups"], bundle["cat_cols"]
    splits = get_cv_splits(X_raw, y_event, groups, config.n_splits, seed=config.seed)
    oof = np.zeros(len(X_raw))
    fold_scores = []
    # censoring-unaware surrogate: higher target = longer survival proxy; negate for risk
    y_target = y_time * (1 - y_event + 0.5)
    for tr, va in splits:
        Xtr, Xva = prepare_fold(X_raw, tr, va, cat_cols)
        est = HistGradientBoostingRegressor(max_iter=min(config.max_estimators, 200), learning_rate=0.05, random_state=config.seed)
        est.fit(Xtr, y_target[tr])
        pred = -est.predict(Xva)
        oof[va] = pred
        fold_scores.append(float(type2_only_c_index(y_time[va].tolist(), y_event[va].tolist(), pred.tolist())))
    Xtr_full, Xte_full = prepare_full(X_raw, bundle["X_test_raw"], cat_cols)
    est = HistGradientBoostingRegressor(max_iter=min(config.max_estimators, 200), learning_rate=0.05, random_state=config.seed)
    est.fit(Xtr_full, y_target)
    test_pred = -est.predict(Xte_full)
    return {
        "name": "hgb_surrogate_experimental",
        "oof": oof,
        "test_pred": test_pred,
        "fold_scores": fold_scores,
        "cv_mean": float(np.mean(fold_scores)),
        "cv_std": float(np.std(fold_scores)),
        "n_features": X_raw.shape[1],
        "note": "censoring-unaware experimental surrogate; not a validated survival model",
    }


def make_submission(test_df: pd.DataFrame, pred: np.ndarray) -> pd.DataFrame:
    sub = pd.DataFrame({"USUBJID": test_df[IDCOL].values, "prediction": np.asarray(pred, dtype=float)})
    return sub


def save_experiment_record(record: Dict[str, Any], out_dir: Path) -> Path:
    _ensure_dir(out_dir)
    p = out_dir / f"experiment_{record['experiment_id']}.json"
    p.write_text(json.dumps(record, indent=2, default=str), encoding="utf-8")
    return p


def run_local_experiment(config: PipelineConfig) -> Dict[str, Any]:
    t0 = time.time()
    out_dir = _ensure_dir(Path(config.out_dir))
    bundle = build_feature_frames(config)
    results = []
    # baseline always runs
    cox_res = run_cox_cv(bundle, config)
    results.append(cox_res)
    # try gb if sklearn available (it is)
    try:
        gb_res = run_gb_cv(bundle, config)
        results.append(gb_res)
    except Exception as e:
        results.append({"name": "hgb_surrogate_experimental", "error": str(e)})

    # select best by cv_mean among successful
    successful = [r for r in results if "cv_mean" in r]
    best = max(successful, key=lambda r: r["cv_mean"])
    sub = make_submission(bundle["test"], best["test_pred"])
    sub_path = out_dir / f"submission_{config.mode}_{best['name']}.csv"
    sub.to_csv(sub_path, index=False)
    # validate submission (path, expected_ids)
    val = validate_submission(str(sub_path), bundle["test"][IDCOL].astype(str).tolist())

    elapsed = time.time() - t0
    # git sha
    sha = "unknown"
    try:
        import subprocess
        repo_root = Path(__file__).resolve().parents[2]
        r = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10, cwd=str(repo_root))
        if r.returncode == 0:
            sha = r.stdout.strip()
    except Exception:
        pass

    record = {
        "experiment_id": f"local-{config.mode}-{int(t0)}",
        "git_commit_sha": sha,
        "mode": config.mode,
        "data_root": config.data_root,
        "feature_pipeline": "novartis_bc.features.engineering.build_patient_features" if config.mode == "final" else "raw_train_columns",
        "preprocessing": "fold-contained fit_category_maps/apply_category_maps + fit_imputer/apply_imputer",
        "n_splits": config.n_splits,
        "seed": config.seed,
        "n_train": int(len(bundle["train"])),
        "n_test": int(len(bundle["test"])),
        "n_features": int(len(bundle["feature_cols"])),
        "models": [{k: v for k, v in r.items() if k not in ("oof", "test_pred")} for r in results],
        "selected_model": best["name"],
        "type2_only_c_index_cv_mean": best["cv_mean"],
        "type2_only_c_index_cv_std": best["cv_std"],
        "cv_fold_scores": best["fold_scores"],
        "execution_seconds": round(elapsed, 3),
        "submission_path": str(sub_path),
        "submission_validation": val,
        "leaderboard_submitted": False,
        "type1_validated": False,
    }
    save_experiment_record(record, out_dir)
    # also save summary
    (out_dir / "latest_experiment.json").write_text(json.dumps(record, indent=2, default=str), encoding="utf-8")
    return record
