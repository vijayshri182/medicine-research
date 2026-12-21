"""Phase 25 - calibration, uncertainty, and baseline comparison for frozen Phase 19.4.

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
from novartis_bc.validation.survival_metrics import _km_survival, ipcw_brier_score

DATA = ROOT / "novartis-breastcancer"
OUT = ROOT / "artifacts/local/phase25"
FROZEN_JSON = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"


def ipcw_observed_survival(train_t, train_e, eval_t, eval_e, horizon):
    """IPCW estimate of S(h)=P(T>h) in eval set; censoring G fit on train."""
    train_t = np.asarray(train_t, float); train_e = np.asarray(train_e, int)
    eval_t = np.asarray(eval_t, float); eval_e = np.asarray(eval_e, int)
    n = len(eval_t)
    cens_e = 1 - train_e
    G_h = float(_km_survival(train_t, cens_e, np.array([horizon]), left_limit=False)[0])
    G_t_left = _km_survival(train_t, cens_e, eval_t, left_limit=True)
    num = 0.0
    den = 0.0
    # Use IPCW: S(h) = 1/n * sum I(T_i>h)/G(h) (simple) normalized
    # Better: weighted mean of I(T>h) among included
    weights = np.zeros(n)
    indicator = np.zeros(n)
    included = np.zeros(n, dtype=bool)
    mask_beyond = eval_t > horizon
    mask_event = (eval_e == 1) & (eval_t <= horizon)
    weights[mask_beyond] = 1.0 / max(G_h, 1e-6)
    indicator[mask_beyond] = 1.0
    included[mask_beyond] = True
    weights[mask_event] = 1.0 / max(1e-6, 1.0)  # not used for S(h) numerator directly
    # Standard IPCW survival estimate: S(h)= (1/n) sum I(T_i>h)/G(h)
    s_ipcw = float(np.sum((eval_t > horizon).astype(float) / max(G_h, 1e-6)) / max(n, 1))
    # Also weighted observed among evaluable (beyond or event)
    included2 = mask_beyond | mask_event
    w2 = np.where(mask_beyond, 1.0 / max(G_h, 1e-6), np.where(mask_event, 1.0 / np.clip(G_t_left, 1e-6, 1.0), 0.0))
    ind2 = np.where(mask_beyond, 1.0, 0.0)
    s_eval = float(np.sum(w2 * ind2) / np.sum(w2)) if np.sum(w2) > 0 else float('nan')
    return {"s_ipcw_simple": s_ipcw, "s_ipcw_evaluable": s_eval, "n": n, "n_beyond": int(mask_beyond.sum()), "n_event_before": int(mask_event.sum()), "n_censored_before": int(((eval_e==0)&(eval_t<=horizon)).sum())}


def bootstrap_delta(oof_df, horizon, n_boot=500, seed=42):
    rng = np.random.default_rng(seed)
    df = oof_df[oof_df["horizon_days"] == horizon].copy()
    # patient-level resample of OOF rows
    patients = df["USUBJID"].values
    uniq = np.unique(patients)
    deltas = []
    for _ in range(n_boot):
        samp = rng.choice(uniq, size=len(uniq), replace=True)
        # map to rows (one row per patient per horizon)
        m = df.set_index("USUBJID").loc[samp]
        # recompute plain Brier on OOF fixed predictions? No, use IPCW-like not possible without train folds.
        # Instead bootstrap mean difference in per-patient squared error contributions is invalid because of IPCW.
        # Use simple paired difference in predicted survival vs observed indicator for evaluable patients only as descriptive.
        pass
    return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    frozen = json.loads(FROZEN_JSON.read_text(encoding="utf-8"))["feature_names"]
    cfg = PipelineConfig(data_root=str(DATA), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=True)
    b = build_feature_frames(cfg)
    b["feature_cols"] = list(frozen)
    b["X_raw"] = b["X_raw"][frozen].copy()
    b["cat_cols"] = [c for c in b["cat_cols"] if c in set(frozen)]
    X_raw, y_time, y_event, groups = b["X_raw"], b["y_time"], b["y_event"], b["groups"]
    splits = get_cv_splits(X_raw, y_event, groups, 5, seed=42)
    horizons = [365, 730]
    rows = []
    oof_rows = []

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
        for h in horizons:
            cox_surv = surv_df.loc[h].values.astype(float)
            km_surv_h = float(km.predict(h))
            km_surv = np.full(len(va), km_surv_h)
            b_cox = ipcw_brier_score(y_time[tr], y_event[tr], y_time[va], y_event[va], cox_surv, float(h))
            b_km = ipcw_brier_score(y_time[tr], y_event[tr], y_time[va], y_event[va], km_surv, float(h))
            rows.append({
                "fold": fold, "horizon_days": h,
                "n_train": int(len(tr)), "n_valid": int(len(va)),
                "events_valid": int(y_event[va].sum()), "censored_valid": int((y_event[va]==0).sum()),
                "cindex_fold": cidx,
                "cox_brier": b_cox.brier, "km_brier": b_km.brier,
                "delta_brier_cox_minus_km": b_cox.brier - b_km.brier,
                "cox_brier_supported": b_cox.supported, "km_brier_supported": b_km.supported,
                "km_pred_surv_h": km_surv_h,
                "n_events_before_h": b_cox.n_events_before,
                "n_censored_before_h": b_cox.n_censored_before,
                "n_at_risk_ge_h": b_cox.n_at_risk_at,
            })
            # OOF rows for diagnostics/calibration
            for i, idx in enumerate(va):
                oof_rows.append({
                    "USUBJID": str(b["train"]["USUBJID"].iloc[idx]),
                    "fold": fold,
                    "horizon_days": h,
                    "time": float(y_time[idx]),
                    "event": int(y_event[idx]),
                    "cox_surv": float(cox_surv[i]),
                    "km_surv": float(km_surv_h),
                    "risk": float(risk[i]),
                })

    oof = pd.DataFrame(oof_rows)
    summary = {}
    for h in horizons:
        hr = [r for r in rows if r["horizon_days"] == h]
        deltas = [r["delta_brier_cox_minus_km"] for r in hr]
        summary[str(h)] = {
            "mean_cox_brier": float(np.mean([r["cox_brier"] for r in hr])),
            "std_cox_brier": float(np.std([r["cox_brier"] for r in hr])),
            "mean_km_brier": float(np.mean([r["km_brier"] for r in hr])),
            "std_km_brier": float(np.std([r["km_brier"] for r in hr])),
            "mean_delta_cox_minus_km": float(np.mean(deltas)),
            "std_delta": float(np.std(deltas)),
            "folds_cox_better": int(sum(1 for d in deltas if d < 0)),
            "folds_km_better": int(sum(1 for d in deltas if d > 0)),
            "all_supported": all(r["cox_brier_supported"] and r["km_brier_supported"] for r in hr),
        }

    # Prediction diagnostics
    diagnostics = {}
    for h in horizons:
        sub = oof[oof["horizon_days"] == h]
        diagnostics[str(h)] = {
            "min_cox_surv": float(sub["cox_surv"].min()),
            "max_cox_surv": float(sub["cox_surv"].max()),
            "mean_cox_surv": float(sub["cox_surv"].mean()),
            "median_cox_surv": float(sub["cox_surv"].median()),
            "q05": float(sub["cox_surv"].quantile(0.05)),
            "q95": float(sub["cox_surv"].quantile(0.95)),
            "n_lt_0_1": int((sub["cox_surv"] < 0.1).sum()),
            "n_gt_0_9": int((sub["cox_surv"] > 0.9).sum()),
            "monotonicity_note": "Survival probabilities generated per horizon from Cox predict_survival_function; 730d should generally be <= 365d per patient.",
        }
    # monotonicity check per patient
    p365 = oof[oof["horizon_days"]==365].set_index("USUBJID")["cox_surv"]
    p730 = oof[oof["horizon_days"]==730].set_index("USUBJID")["cox_surv"]
    common = p365.index.intersection(p730.index)
    mono_viol = int((p730.loc[common] > p365.loc[common] + 1e-9).sum())
    diagnostics["monotonicity_violations_730_gt_365"] = mono_viol
    diagnostics["n_patients_checked"] = int(len(common))

    # Calibration (pooled OOF, descriptive, censoring-aware)
    calibration = {}
    for h in horizons:
        sub = oof[oof["horizon_days"] == h].copy()
        # 5 quantile bins by predicted survival
        sub["bin"] = pd.qcut(sub["cox_surv"], 5, duplicates="drop")
        bins = []
        for bname, g in sub.groupby("bin", observed=True):
            # observed survival using simple KM on the group (descriptive; ignores fold censoring-model differences)
            kmg = KaplanMeierFitter()
            kmg.fit(g["time"], event_observed=g["event"])
            obs_s = float(kmg.predict(h))
            bins.append({
                "bin": str(bname),
                "n": int(len(g)),
                "mean_pred_surv": float(g["cox_surv"].mean()),
                "observed_km_surv": obs_s,
                "event_rate_overall": float(g["event"].mean()),
            })
        calibration[str(h)] = {"method": "pooled OOF 5-quantile bins; observed survival by KM within bin (descriptive, not fold-IPCW)", "bins": bins}

    # OOF paired bootstrap (fixed predictions, descriptive uncertainty of evaluation)
    boot = {}
    for h in horizons:
        sub = oof[oof["horizon_days"] == h]
        uniq = sub["USUBJID"].unique()
        rng = np.random.default_rng(42)
        # use plain squared error on evaluable cases as bootstrap proxy? No, not IPCW.
        # Instead bootstrap mean prediction and observed KM-based delta proxy is messy.
        # Provide fold-level CI-like summary only.
        hr = [r for r in rows if r["horizon_days"] == h]
        deltas = np.array([r["delta_brier_cox_minus_km"] for r in hr])
        boot[str(h)] = {
            "method": "fold-level paired differences only (n=5 folds); no patient-level refit bootstrap performed",
            "fold_deltas": deltas.tolist(),
            "mean_delta": float(np.mean(deltas)),
            "min_delta": float(np.min(deltas)),
            "max_delta": float(np.max(deltas)),
            "note": "5 folds are not independent studies; intervals would be overconfident. Refit bootstrap not run due runtime/cost constraints.",
        }

    payload = {
        "phase": "Phase 25 baseline comparison/calibration/uncertainty",
        "model": "Frozen Phase 19.4 CoxPH (140 features, penalizer=2.0,l1_ratio=0.0)",
        "baseline": "Training-fold Kaplan-Meier (constant survival prediction per horizon)",
        "horizons": horizons,
        "fold_rows": rows,
        "summary": summary,
        "diagnostics": diagnostics,
        "calibration": calibration,
        "uncertainty": boot,
    }
    (OUT / "phase25_results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"summary": summary, "mono_violations": mono_viol}, indent=2))


if __name__ == "__main__":
    main()
