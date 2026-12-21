"""Phase 23 - endpoint/censoring/horizon audit (local, no submission)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from lifelines import KaplanMeierFitter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "novartis-breastcancer"
OUT = ROOT / "artifacts/local/phase23"
DOC = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase23"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    train = pd.read_csv(DATA / "train.csv")
    test = pd.read_csv(DATA / "test.csv")
    t = train["PROGRESSDAY"].astype(float)
    e = train["PROGRESS"].astype(int)
    km = KaplanMeierFitter()
    km.fit(t, event_observed=1 - e)
    horizons = []
    for h in [180, 365, 540, 730, 1095]:
        horizons.append({
            "horizon_days": h,
            "events_before_or_at": int(((e == 1) & (t <= h)).sum()),
            "censored_before_or_at": int(((e == 0) & (t <= h)).sum()),
            "at_risk_ge_horizon": int((t >= h).sum()),
            "km_censoring_survival_G_h": float(km.predict(h)),
        })
    payload = {
        "phase": "Phase 23 endpoint/censoring audit",
        "train_rows": int(len(train)),
        "test_rows": int(len(test)),
        "train_studytype_counts": {str(k): int(v) for k, v in train["STUDYTYPE"].value_counts().to_dict().items()},
        "test_studytype_counts": {str(k): int(v) for k, v in test["STUDYTYPE"].value_counts().to_dict().items()},
        "events": int(e.sum()),
        "censored": int((1 - e).sum()),
        "event_rate": float(e.mean()),
        "time_min": float(t.min()),
        "time_q25": float(t.quantile(0.25)),
        "time_median": float(t.median()),
        "time_q75": float(t.quantile(0.75)),
        "time_max": float(t.max()),
        "horizons": horizons,
    }
    (OUT / "phase23_endpoint_audit.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"events": payload["events"], "censored": payload["censored"], "n": payload["train_rows"]}, indent=2))


if __name__ == "__main__":
    main()
