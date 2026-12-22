"""Phase 27 - full-pipeline OOB bootstrap for frozen Phase 19.4.

No model changes. No Kaggle submission. No package installs.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter, KaplanMeierFitter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from novartis_bc.pipeline import PipelineConfig, build_feature_frames, get_cv_splits, prepare_fold
from novartis_bc.validation.metrics import harrell_c_index
from novartis_bc.validation.survival_metrics import ipcw_brier_score

DATA = ROOT / "novartis-breastcancer"
OUT = ROOT / "artifacts/local/phase27"
FROZEN_JSON = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"


def fit_prep(X_raw, tr_idx, va_idx, cat_cols):
    # fold-contained preprocessing (unweighted; documented limitation)
    return prepare_fold(X_raw, tr_idx, va_idx, cat_cols)


def run_one_replicate(X_raw, y_time, y_event, cat_cols, horizons, rng):
    n = len(X_raw)
    samp = rng.integers(0, n, size=n)
    # unique in-bag with weights
    uniq, counts = np.unique(samp, return_counts=True)
    inbag = uniq
    weights = counts.astype(float)
    oob_mask = np.ones(n, dtype=bool)
    oob_mask[inbag] = False
    oob = np.where(oob_mask)[0]
    if len(oob) < 50 or len(inbag) < 100:
        return None, "too_small_split"
    # safety: no overlap
    assert len(set(inbag.tolist()) & set(oob.tolist())) == 0

    Xtr, Xva = fit_prep(X_raw, inbag, oob, cat_cols)
    dtr = Xtr.copy()
    dtr["PROGRESSDAY"] = y_time[inbag]
    dtr["PROGRESS"] = y_event[inbag]
    dtr["_w"] = weights
    try:
        cox = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
        cox.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", weights_col="_w", show_progress=False)
    except Exception as e:
        return None, f"cox_fit_error:{type(e).__name__}"
    try:
        km = KaplanMeierFitter()
        km.fit(y_time[inbag], event_observed=y_event[inbag], weights=weights)
    except Exception as e:
        return None, f"km_fit_error:{type(e).__name__}"

    risk = cox.predict_partial_hazard(Xva).values.ravel()
    surv_df = cox.predict_survival_function(Xva, times=horizons)
    res = {"n_inbag_unique": int(len(inbag)), "n_oob": int(len(oob)), "oob_events": int(y_event[oob].sum()), "oob_censored": int((y_event[oob]==0).sum())}
    for h in horizons:
        cox_surv = surv_df.loc[h].values.astype(float)
        km_surv = np.full(len(oob), float(km.predict(h)))
        bcox = ipcw_brier_score(y_time[inbag], y_event[inbag], y_time[oob], y_event[oob], cox_surv, float(h))
        bkm = ipcw_brier_score(y_time[inbag], y_event[inbag], y_time[oob], y_event[oob], km_surv, float(h))
        if not (np.isfinite(bcox.brier) and np.isfinite(bkm.brier)):
            return None, f"nonfinite_brier_h{h}"
        res[f"cox_brier_{h}"] = bcox.brier
        res[f"km_brier_{h}"] = bkm.brier
        res[f"delta_{h}"] = bcox.brier - bkm.brier
        res[f"supported_{h}"] = bool(bcox.supported and bkm.supported)
    return res, None


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    frozen = json.loads(FROZEN_JSON.read_text(encoding="utf-8"))["feature_names"]
    cfg = PipelineConfig(data_root=str(DATA), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=True)
    b = build_feature_frames(cfg)
    b["feature_cols"] = list(frozen)
    b["X_raw"] = b["X_raw"][frozen].copy()
    b["cat_cols"] = [c for c in b["cat_cols"] if c in set(frozen)]
    X_raw, y_time, y_event = b["X_raw"], b["y_time"], b["y_event"]
    horizons = [365, 730]

    # Reproduce reference (Phase 25/26 point estimate) quickly
    splits = get_cv_splits(X_raw, y_event, b["groups"], 5, seed=42)
    ref = {str(h): [] for h in horizons}
    for tr, va in splits:
        Xtr, Xva = prepare_fold(X_raw, tr, va, b["cat_cols"])
        dtr = Xtr.copy(); dtr["PROGRESSDAY"] = y_time[tr]; dtr["PROGRESS"] = y_event[tr]
        cox = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
        cox.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        km = KaplanMeierFitter(); km.fit(y_time[tr], event_observed=y_event[tr])
        surv_df = cox.predict_survival_function(Xva, times=horizons)
        for h in horizons:
            cox_surv = surv_df.loc[h].values.astype(float)
            km_surv = np.full(len(va), float(km.predict(h)))
            bcox = ipcw_brier_score(y_time[tr], y_event[tr], y_time[va], y_event[va], cox_surv, float(h))
            bkm = ipcw_brier_score(y_time[tr], y_event[tr], y_time[va], y_event[va], km_surv, float(h))
            ref[str(h)].append(bcox.brier - bkm.brier)
    ref_summary = {h: {"mean_delta": float(np.mean(v)), "fold_deltas": v} for h,v in ref.items()}

    # Pilot
    rng = np.random.default_rng(42)
    pilot_n = 10
    pilot = []
    pilot_fail = []
    for i in range(pilot_n):
        r, err = run_one_replicate(X_raw, y_time, y_event, b["cat_cols"], horizons, rng)
        if err:
            pilot_fail.append({"rep": i, "error": err})
        else:
            pilot.append(r)

    # Main run
    n_boot = 200
    results = list(pilot)
    failures = list(pilot_fail)
    for i in range(pilot_n, n_boot):
        r, err = run_one_replicate(X_raw, y_time, y_event, b["cat_cols"], horizons, rng)
        if err:
            failures.append({"rep": i, "error": err})
        else:
            results.append(r)

    summary = {}
    for h in horizons:
        deltas = np.array([r[f"delta_{h}"] for r in results])
        summary[str(h)] = {
            "n_success": int(len(deltas)),
            "n_failed": int(len(failures)),
            "point_estimate_cv_delta": ref_summary[str(h)]["mean_delta"],
            "bootstrap_mean_delta": float(np.mean(deltas)) if len(deltas) else None,
            "bootstrap_std_delta": float(np.std(deltas)) if len(deltas) else None,
            "ci95_percentile_lo": float(np.quantile(deltas, 0.025)) if len(deltas) else None,
            "ci95_percentile_hi": float(np.quantile(deltas, 0.975)) if len(deltas) else None,
            "p_delta_lt_0": float(np.mean(deltas < 0)) if len(deltas) else None,
            "min_delta": float(np.min(deltas)) if len(deltas) else None,
            "max_delta": float(np.max(deltas)) if len(deltas) else None,
        }

    payload = {
        "phase": "Phase 27 full-pipeline OOB bootstrap",
        "design": "Patient-level bootstrap resampling of 1146 IDs with replacement; unique in-bag with weights for CoxPH/KM/censoring; OOB held-out evaluation; no original-patient train/val overlap. Preprocessing fit on in-bag (unweighted, documented limitation).",
        "estimand": "Approximate training+evaluation sampling uncertainty of delta Brier (CoxPH-KM) under OOB resampling; NOT identical to 5-fold CV estimand.",
        "n_requested": n_boot,
        "seed": 42,
        "horizons": horizons,
        "reference_reproduction_cv": ref_summary,
        "summary": summary,
        "n_success_total": len(results),
        "n_failed_total": len(failures),
        "failures": failures[:20],
        "runtime_seconds": round(time.time()-t0, 2),
    }
    (OUT / "phase27_bootstrap.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"summary": summary, "runtime_seconds": payload["runtime_seconds"], "n_success": len(results), "n_failed": len(failures)}, indent=2))


if __name__ == "__main__":
    main()
