"""Patient-level aggregation of longitudinal tables (Day-99 restricted)."""
from __future__ import annotations

from typing import Dict, List, Optional


def _day_of(row: dict, day_col: str) -> Optional[float]:
    v = row.get(day_col, "").strip()
    if v == "":
        return None
    try:
        return float(v)
    except ValueError:
        return None


def _num(v) -> Optional[float]:
    if v is None:
        return None
    s = str(v).strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def aggregate_numeric_by_patient(
    rows: List[dict],
    *,
    day_col: str,
    value_cols: List[str],
    cutoff_day: float = 99.0,
) -> Dict[str, dict]:
    """Aggregate numeric longitudinal observations with day <= cutoff.

    Returns {patient_id: {col_count, col_mean, col_min, col_max, col_last_day, ...}}.
    """
    out: Dict[str, dict] = {}
    for r in rows:
        pid = r["USUBJID"]
        d = _day_of(r, day_col)
        if d is None or d > cutoff_day:
            continue
        agg = out.setdefault(pid, {"n_obs": 0})
        agg["n_obs"] += 1
        for c in value_cols:
            v = _num(r.get(c))
            if v is None:
                continue
            agg.setdefault(c + "_count", 0)
            agg[c + "_count"] += 1
            agg.setdefault(c + "_sum", 0.0)
            agg[c + "_sum"] += v
            if c + "_min" not in agg or v < agg[c + "_min"]:
                agg[c + "_min"] = v
            if c + "_max" not in agg or v > agg[c + "_max"]:
                agg[c + "_max"] = v
            # last by day
            if c + "_last_day" not in agg or d >= agg[c + "_last_day"]:
                agg[c + "_last_day"] = d
                agg[c + "_last"] = v
    # finalize means
    for pid, agg in out.items():
        for c in value_cols:
            cnt = agg.get(c + "_count", 0)
            if cnt > 0:
                agg[c + "_mean"] = agg[c + "_sum"] / cnt
            agg.pop(c + "_sum", None)
    return out


def ecog_trajectory(rows: List[dict], cutoff_day: float = 99.0) -> Dict[str, dict]:
    obs = aggregate_numeric_by_patient(rows, day_col="ECOGDAY", value_cols=["ECOG"], cutoff_day=cutoff_day)
    return obs


def vital_signs_summary(rows: List[dict], cutoff_day: float = 99.0) -> Dict[str, dict]:
    return aggregate_numeric_by_patient(
        rows, day_col="VSTESTDAY",
        value_cols=["HRTRATE", "DIABP", "SYSBP", "WEIGHT", "HEIGHT"],
        cutoff_day=cutoff_day,
    )