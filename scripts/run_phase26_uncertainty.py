"""Phase 26 - independent uncertainty/robustness assessment for Phase 25 comparison.

No model changes. No Kaggle submission. No package installs.
"""
from __future__ import annotations

import json
import sys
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
OUT = ROOT / "artifacts/local/phase26"
FROZEN_JSON = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"


def build_oof():
    frozen = json.loads(FROZEN_JSON.read_text(encoding="utf-8"))["feature_names"]
    cfg = PipelineConfig(data_root=str(DATA), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=True)
    b = build_feature_frames(cfg)
    b["feature_cols"] = list(frozen)
    b["X_raw"] = b["X_raw"][frozen].copy()
    b["cat_cols"] = [c for c in b["cat_cols"] if c in set(frozen)]
    X_raw, y_time, y_event, groups = b["X_raw"], b["y_time"], b["y_event"], b["groups"]
    splits = get_cv_splits(X_raw, y_event, groups, 5, seed=42)
    horizons = [365, 730]
    oof_rows = []
    fold_rows = []
    fold_train = {}
    for fold, (tr, va) in enumerate(splits, start=1):
        Xtr, Xva = prepare_fold(X_raw, tr, va, b["cat_cols"])
        dtr = Xtr.copy(); dtr["PROGRESSDAY"] = y_time[tr]; dtr["PROGRESS"] = y_event[tr]
        cox = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
        cox.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        risk = cox.predict_partial_hazard(Xva).values.ravel()
        cidx = float(harrell_c_index(y_time[va].tolist(), y_event[va].tolist(), risk.tolist()))
        surv_df = cox.predict_survival_function(Xva, times=horizons)
        km = KaplanMeierFitter()
        km.fit(y_time[tr], event_observed=y_event[tr])
        fold_train[fold] = {"time": y_time[tr].astype(float), "event": y_event[tr].astype(int)}
        for h in horizons:
            cox_surv = surv_df.loc[h].values.astype(float)
            km_surv_h = float(km.predict(h))
            km_surv = np.full(len(va), km_surv_h)
            b_cox = ipcw_brier_score(y_time[tr], y_event[tr], y_time[va], y_event[va], cox_surv, float(h))
            b_km = ipcw_brier_score(y_time[tr], y_event[tr], y_time[va], y_event[va], km_surv, float(h))
            fold_rows.append({"fold": fold, "horizon_days": h, "cox_brier": b_cox.brier, "km_brier": b_km.brier, "delta": b_cox.brier-b_km.brier, "cindex": cidx})
            for i, idx in enumerate(va):
                oof_rows.append({"USUBJID": str(b["train"]["USUBJID"].iloc[idx]), "fold": fold, "horizon_days": h, "time": float(y_time[idx]), "event": int(y_event[idx]), "cox_surv": float(cox_surv[i]), "km_surv": float(km_surv_h)})
    return pd.DataFrame(oof_rows), pd.DataFrame(fold_rows), fold_train


def oof_paired_bootstrap(oof, fold_train, horizon, n_boot=2000, seed=42):
    rng = np.random.default_rng(seed)
    sub = oof[oof["horizon_days"] == horizon].copy()
    # one row per patient
    pats = sub["USUBJID"].values
    n = len(pats)
    deltas = []
    failed = 0
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        samp = sub.iloc[idx]
        # compute Brier per fold using original fold's train censoring distribution
        cox_parts = []
        km_parts = []
        total_n = 0
        ok = True
        for fold, g in samp.groupby("fold"):
            ft = fold_train[fold]
            try:
                bc = ipcw_brier_score(ft["time"], ft["event"], g["time"].values, g["event"].values, g["cox_surv"].values, float(horizon))
                bk = ipcw_brier_score(ft["time"], ft["event"], g["time"].values, g["event"].values, g["km_surv"].values, float(horizon))
            except Exception:
                ok = False
                break
            if not (np.isfinite(bc.brier) and np.isfinite(bk.brier)):
                ok = False
                break
            # aggregate weighted by n? ipcw_brier_score returns per-eval-set score; combine by total weighted sum
            # easier: recompute on pooled but that breaks fold censoring. Instead weighted average by fold n.
            cox_parts.append((bc.brier, len(g)))
            km_parts.append((bk.brier, len(g)))
            total_n += len(g)
        if not ok or total_n == 0:
            failed += 1
            continue
        cox_b = sum(b*n for b,n in cox_parts)/total_n
        km_b = sum(b*n for b,n in km_parts)/total_n
        deltas.append(cox_b - km_b)
    deltas = np.array(deltas)
    point = float(np.mean([r for r in deltas[:0]]))  # placeholder
    return {
        "horizon_days": horizon,
        "n_boot_requested": n_boot,
        "n_boot_success": int(len(deltas)),
        "n_boot_failed": int(failed),
        "delta_mean": float(np.mean(deltas)) if len(deltas) else None,
        "delta_std": float(np.std(deltas)) if len(deltas) else None,
        "ci95_lo": float(np.quantile(deltas, 0.025)) if len(deltas) else None,
        "ci95_hi": float(np.quantile(deltas, 0.975)) if len(deltas) else None,
        "p_delta_lt_0": float(np.mean(deltas < 0)) if len(deltas) else None,
        "p_delta_ge_0": float(np.mean(deltas >= 0)) if len(deltas) else None,
        "method": "OOF paired patient bootstrap (resample patients with replacement from pooled OOF; fold-specific train censoring KM reused; no model refit). Conditional on fitted OOF predictions.",
    }, deltas


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    oof, fold_rows, fold_train = build_oof()
    horizons = [365, 730]

    # Reproduce Phase 25
    repro = {}
    for h in horizons:
        hr = fold_rows[fold_rows["horizon_days"]==h]
        repro[str(h)] = {
            "mean_cox_brier": float(hr["cox_brier"].mean()),
            "mean_km_brier": float(hr["km_brier"].mean()),
            "mean_delta": float(hr["delta"].mean()),
            "folds_cox_better": int((hr["delta"] < 0).sum()),
            "fold_deltas": hr["delta"].tolist(),
        }

    # OOF paired bootstrap
    boot_results = {}
    for h in horizons:
        res, _ = oof_paired_bootstrap(oof, fold_train, h, n_boot=500, seed=42)
        # set point estimate from actual OOF
        sub = oof[oof["horizon_days"]==h]
        # actual point estimate using fold-wise aggregation
        hr = fold_rows[fold_rows["horizon_days"]==h]
        res["point_estimate_delta"] = float(hr["delta"].mean())
        boot_results[str(h)] = res

    # Robustness: leave-one-fold-out summary
    l1o = {}
    for h in horizons:
        hr = fold_rows[fold_rows["horizon_days"]==h]
        deltas = hr["delta"].values
        l1o[str(h)] = []
        for i in range(len(deltas)):
            rest = np.delete(deltas, i)
            l1o[str(h)].append({"left_out_fold": int(hr.iloc[i]["fold"]), "mean_delta_remaining": float(np.mean(rest)), "remaining_cox_better": int(np.sum(rest < 0))})

    payload = {
        "phase": "Phase 26 uncertainty/robustness",
        "reproduction_phase25": repro,
        "oof_paired_bootstrap": boot_results,
        "leave_one_fold_out": l1o,
        "limitations": [
            "OOF paired bootstrap is conditional on fixed OOF predictions; does not refit CoxPH/KM/censoring models per replicate.",
            "Full-pipeline patient bootstrap not executed (runtime/complexity; would require careful duplicate-patient handling to prevent leakage).",
            "5 folds are not independent studies.",
            "No sksurv library comparison; time-dependent AUC blocked.",
        ],
    }
    (OUT / "phase26_uncertainty.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"repro": repro, "boot_365": boot_results["365"], "boot_730": boot_results["730"]}, indent=2))


if __name__ == "__main__":
    main()
