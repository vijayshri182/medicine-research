"""Phase 24 - fold-specific censoring-aware evaluation for frozen Phase 19.4 reference.

No Kaggle submission. No baseline changes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from lifelines import CoxPHFitter

from novartis_bc.pipeline import PipelineConfig, build_feature_frames, get_cv_splits, prepare_fold
from novartis_bc.validation.metrics import harrell_c_index
from novartis_bc.validation.survival_metrics import ipcw_brier_score

DATA = ROOT / "novartis-breastcancer"
OUT = ROOT / "artifacts/local/phase24"
FROZEN_JSON = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"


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
    for fold, (tr, va) in enumerate(splits, start=1):
        Xtr, Xva = prepare_fold(X_raw, tr, va, b["cat_cols"])
        dtr = Xtr.copy(); dtr["PROGRESSDAY"] = y_time[tr]; dtr["PROGRESS"] = y_event[tr]
        m = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
        m.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        risk = m.predict_partial_hazard(Xva).values.ravel()
        cidx = float(harrell_c_index(y_time[va].tolist(), y_event[va].tolist(), risk.tolist()))
        # survival probability at horizon: S(t|x) from fitted baseline + partial hazard
        surv = m.predict_survival_function(Xva, times=horizons)
        # surv is DataFrame indexed by times, columns=patients
        for h in horizons:
            pred_surv_h = surv.loc[h].values.astype(float)
            brier = ipcw_brier_score(y_time[tr], y_event[tr], y_time[va], y_event[va], pred_surv_h, float(h))
            rows.append({
                "fold": fold,
                "horizon_days": h,
                "n_train": int(len(tr)),
                "n_valid": int(len(va)),
                "events_valid": int(y_event[va].sum()),
                "censored_valid": int((y_event[va] == 0).sum()),
                "cindex_fold": cidx,
                "brier": brier.brier,
                "brier_supported": brier.supported,
                "brier_reason": brier.reason,
                "n_events_before_h": brier.n_events_before,
                "n_censored_before_h": brier.n_censored_before,
                "n_at_risk_ge_h": brier.n_at_risk_at,
                "ipcw_min": brier.ipcw_min,
                "ipcw_max": brier.ipcw_max,
            })
    payload = {
        "phase": "Phase 24 fold evaluation",
        "model": "Phase 19.4 frozen CoxPH reference (140 features, penalizer=2.0,l1_ratio=0.0)",
        "horizons": horizons,
        "rows": rows,
    }
    # aggregates
    for h in horizons:
        hr = [r for r in rows if r["horizon_days"] == h]
        payload[f"summary_{h}"] = {
            "mean_brier": float(np.mean([r["brier"] for r in hr])),
            "std_brier": float(np.std([r["brier"] for r in hr])),
            "all_supported": all(r["brier_supported"] for r in hr),
        }
    (OUT / "phase24_fold_eval.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({k:v for k,v in payload.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
