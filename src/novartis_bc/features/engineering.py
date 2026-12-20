"""Feature engineering: patient-level longitudinal aggregation (Day-99 restricted)."""
from __future__ import annotations

from typing import Dict, List

from .aggregation import aggregate_numeric_by_patient


def qs_features(rows: List[dict], cutoff_day: float = 99.0) -> Dict[str, dict]:
    base = aggregate_numeric_by_patient(
        rows, day_col="QSDAY",
        value_cols=["SCORE1", "SCORE2", "SCORE3"],
        cutoff_day=cutoff_day,
    )
    # QS2 has SCORE4/5 on separate table; merged by caller. Add count of obs.
    for pid, agg in base.items():
        agg["qs_n_obs"] = agg.get("n_obs", 0)
    return base


def qs2_features(rows: List[dict], cutoff_day: float = 99.0) -> Dict[str, dict]:
    base = aggregate_numeric_by_patient(
        rows, day_col="QSDAY",
        value_cols=["SCORE4", "SCORE5"],
        cutoff_day=cutoff_day,
    )
    for pid, agg in base.items():
        agg["qs2_n_obs"] = agg.get("n_obs", 0)
    return base


def prior_med_features(rows: List[dict], cutoff_day: float = 99.0) -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for r in rows:
        pid = r["USUBJID"]
        try:
            start = float(r["PTMEDSTARTDAY"])
        except (ValueError, TypeError):
            continue
        if start > cutoff_day:
            continue
        agg = out.setdefault(pid, {
            "prior_med_count": 0,
            "prior_med_ongoing_count": 0,
            "prior_med_unique_names": set(),
        })
        agg["prior_med_count"] += 1
        end_raw = r.get("PTMEDENDDAY", "").strip()
        try:
            end = float(end_raw) if end_raw else None
        except ValueError:
            end = None
        if end is None or end > cutoff_day:
            agg["prior_med_ongoing_count"] += 1
        name = r.get("PTMEDNAM", "").strip()
        if name:
            agg["prior_med_unique_names"].add(name)
    for pid, agg in out.items():
        agg["prior_med_unique_count"] = len(agg.pop("prior_med_unique_names"))
    return out


def prior_rad_features(rows: List[dict], cutoff_day: float = 99.0) -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for r in rows:
        pid = r["USUBJID"]
        try:
            start = float(r["RADIOSTARTDAY"])
        except (ValueError, TypeError):
            continue
        if start > cutoff_day:
            continue
        agg = out.setdefault(pid, {
            "prior_rad_count": 0,
            "prior_rad_loc_set": set(),
        })
        agg["prior_rad_count"] += 1
        loc = r.get("RADIOLOC", "").strip()
        if loc:
            agg["prior_rad_loc_set"].add(loc)
    for pid, agg in out.items():
        agg["prior_rad_unique_loc"] = len(agg.pop("prior_rad_loc_set"))
    return out


def prior_sur_features(rows: List[dict], cutoff_day: float = 99.0) -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    for r in rows:
        pid = r["USUBJID"]
        try:
            day = float(r["SURGERYDAY"])
        except (ValueError, TypeError):
            continue
        if day > cutoff_day:
            continue
        agg = out.setdefault(pid, {
            "prior_sur_count": 0,
            "prior_sur_resid_yes": 0,
        })
        agg["prior_sur_count"] += 1
        if r.get("SURGERYRESIDIS", "").strip().upper() in ("Y", "YES", "1"):
            agg["prior_sur_resid_yes"] += 1
    return out


def build_patient_features(data_root: str, split: str, cutoff_day: float = 99.0) -> List[dict]:
    from ..data.loader import load_baseline, load_longitudinal
    base = load_baseline(data_root, split)
    maps = {}
    # VS
    vs_rows = load_longitudinal(data_root, split, "VS")
    from .aggregation import vital_signs_summary
    maps["vs"] = vital_signs_summary(vs_rows, cutoff_day)
    # ECOG
    ecog_rows = load_longitudinal(data_root, split, "ECOG")
    from .aggregation import ecog_trajectory
    maps["ecog"] = ecog_trajectory(ecog_rows, cutoff_day)
    # ECG
    ecg_rows = load_longitudinal(data_root, split, "ECG")
    from .aggregation import ecg_features
    maps["ecg"] = ecg_features(ecg_rows, cutoff_day)
    # QS1
    qs1_rows = load_longitudinal(data_root, split, "QS1")
    maps["qs1"] = qs_features(qs1_rows, cutoff_day)
    # QS2
    qs2_rows = load_longitudinal(data_root, split, "QS2")
    maps["qs2"] = qs2_features(qs2_rows, cutoff_day)
    # Prior
    med_rows = load_longitudinal(data_root, split, "PriorMED")
    maps["prior_med"] = prior_med_features(med_rows, cutoff_day)
    rad_rows = load_longitudinal(data_root, split, "PriorRAD")
    maps["prior_rad"] = prior_rad_features(rad_rows, cutoff_day)
    sur_rows = load_longitudinal(data_root, split, "PriorSUR")
    maps["prior_sur"] = prior_sur_features(sur_rows, cutoff_day)

    out = []
    for r in base:
        pid = r["USUBJID"]
        new = dict(r)
        for prefix, fmap in maps.items():
            agg = fmap.get(pid, {})
            for k, v in agg.items():
                if isinstance(v, set):
                    v = len(v)
                new[f"{prefix}__{k}"] = v if v is not None else 0
        out.append(new)
    # fill missing aggregated features with 0
    all_keys = set()
    for r in out:
        all_keys.update(r.keys())
    # align to train schema when building test
    if split == "test":
        try:
            train_rows = build_patient_features(data_root, "train", cutoff_day)
            all_keys.update(k for k in train_rows[0].keys() if k not in ("PROGRESS", "PROGRESSDAY"))
        except Exception:
            pass
    for r in out:
        for k in all_keys:
            if k not in r:
                r[k] = 0
            elif r[k] is None:
                r[k] = 0
    return out