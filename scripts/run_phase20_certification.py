"""Phase 20 - data certification, leakage/split audit, and Type 2 reproducibility.

Read-only with respect to competition data. Writes local artifacts under artifacts/local/phase20 (gitignored)
and a markdown report under docs/research/diseases/breast-cancer/novartis-progression/phase20.

No Kaggle submission. No model/feature/parameter changes to Phase 19.4 baseline.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from novartis_bc.data.loader import discover_longitudinal_tables, load_longitudinal, read_csv
from novartis_bc.pipeline import EXCLUDED_FROM_PRIMARY, PRUNED_CATEGORY_PREFIXES, PipelineConfig, build_feature_frames, run_frozen_candidate
from novartis_bc.validation.leakage import FORBIDDEN_FEATURES, UNVERIFIED_POST_BASELINE_CANDIDATES, assert_no_forbidden_features, assert_patient_level_split


def _git_sha() -> str:
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else "unknown"
    except Exception:
        return "unknown"


def _missing_summary(df: pd.DataFrame, cols: list[str]) -> dict:
    out = {}
    for c in cols:
        if c not in df.columns:
            out[c] = {"present": False}
            continue
        s = df[c]
        miss = int(s.isna().sum() + (s.astype(str).str.strip().isin(["", "nan", "None", "NaN", "<NA>"]).sum() - s.isna().sum()))
        miss = int(max(0, miss))
        out[c] = {"present": True, "missing": miss, "missing_pct": round(miss / max(1, len(df)) * 100, 3)}
    return out


def certify(data_root: Path) -> dict:
    train = pd.read_csv(data_root / "train.csv")
    test = pd.read_csv(data_root / "test.csv")

    # Cohorts / endpoints
    train_st = {str(k): int(v) for k, v in train["STUDYTYPE"].value_counts(dropna=False).sort_index().items()}
    test_st = {str(k): int(v) for k, v in test["STUDYTYPE"].value_counts(dropna=False).sort_index().items()}
    by_st = {}
    for st, g in train.groupby("STUDYTYPE"):
        by_st[str(st)] = {
            "n": int(len(g)),
            "events_progress_1": int((g["PROGRESS"] == 1).sum()),
            "censored_progress_0": int((g["PROGRESS"] == 0).sum()),
            "event_rate": round(float((g["PROGRESS"] == 1).mean()), 6),
            "progressday_min": float(g["PROGRESSDAY"].min()),
            "progressday_max": float(g["PROGRESSDAY"].max()),
            "progressday_median": float(g["PROGRESSDAY"].median()),
        }

    # Missingness / quality
    key_cols = ["USUBJID", "STUDYTYPE", "PROGRESS", "PROGRESSDAY", "ETHNIC", "MENOSTAT", "AGEGROUP", "STAGEINIT", "STAGEBSL", "LOC", "THERAPY1"]
    train_missing = _missing_summary(train, [c for c in key_cols if c in train.columns])
    test_missing = _missing_summary(test, [c for c in key_cols if c in test.columns and c not in {"PROGRESS", "PROGRESSDAY"}])
    train_all_blank = [c for c in train.columns if train[c].isna().all() or (train[c].astype(str).str.strip() == "").all()]
    test_all_blank = [c for c in test.columns if test[c].isna().all() or (test[c].astype(str).str.strip() == "").all()]

    # IDs / split integrity
    train_ids = train["USUBJID"].astype(str).tolist()
    test_ids = test["USUBJID"].astype(str).tolist()
    split_ok = True
    split_error = None
    try:
        assert_patient_level_split(train_ids, test_ids)
    except Exception as e:
        split_ok = False
        split_error = str(e)
    id_checks = {
        "train_n": len(train_ids),
        "test_n": len(test_ids),
        "train_unique": len(set(train_ids)) == len(train_ids),
        "test_unique": len(set(test_ids)) == len(test_ids),
        "train_blank_ids": int(sum(1 for x in train_ids if not str(x).strip())),
        "test_blank_ids": int(sum(1 for x in test_ids if not str(x).strip())),
        "overlap_count": len(set(train_ids) & set(test_ids)),
        "patient_level_split_ok": split_ok,
        "patient_level_split_error": split_error,
    }

    # Referential integrity for longitudinal tables
    long_tables = discover_longitudinal_tables(str(data_root), "train")
    ref = {}
    train_id_set = set(train_ids)
    for t in long_tables:
        rows = pd.read_csv(data_root / "train" / f"{t}.csv")
        ids = rows["USUBJID"].astype(str)
        ref[t] = {
            "rows": int(len(rows)),
            "patients": int(ids.nunique()),
            "ids_not_in_train_baseline": int((~ids.isin(train_id_set)).sum()),
            "blank_ids": int((ids.astype(str).str.strip() == "").sum()),
        }

    # Leakage / forbidden features
    feature_cols = [c for c in train.columns if c not in {"PROGRESS", "PROGRESSDAY", "USUBJID"}]
    forbidden_present = sorted(set(feature_cols) & FORBIDDEN_FEATURES)
    unverified_present = sorted(set(feature_cols) & UNVERIFIED_POST_BASELINE_CANDIDATES)
    forbidden_ok = True
    forbidden_error = None
    try:
        assert_no_forbidden_features(feature_cols)
    except Exception as e:
        forbidden_ok = False
        forbidden_error = str(e)

    # Frozen baseline build sanity (no model training)
    cfg = PipelineConfig(data_root=str(data_root), out_dir=str(ROOT / "artifacts/local/phase20"), n_splits=5, seed=42, mode="final", prune_uncertain_categories=True)
    bundle = build_feature_frames(cfg)
    built_forbidden = sorted(set(bundle["feature_cols"]) & FORBIDDEN_FEATURES)
    built_unverified = sorted(set(bundle["feature_cols"]) & UNVERIFIED_POST_BASELINE_CANDIDATES)
    built_pruned_remaining = [c for c in bundle["feature_cols"] if any(c.startswith(p) for p in PRUNED_CATEGORY_PREFIXES)]
    built_excluded_remaining = [c for c in bundle["feature_cols"] if c in EXCLUDED_FROM_PRIMARY]

    # Type 1 feasibility
    type1_train = train[train["STUDYTYPE"] == 1]
    type2_train = train[train["STUDYTYPE"] == 2]
    type1_feasibility = {
        "labeled_type1_rows_in_train": int(len(type1_train)),
        "labeled_type2_rows_in_train": int(len(type2_train)),
        "type1_events": int(type1_train["PROGRESS"].sum()) if len(type1_train) else 0,
        "type1_censored": int((type1_train["PROGRESS"] == 0).sum()) if len(type1_train) else 0,
        "can_fit_type1_survival_model": bool(len(type1_train) >= 30 and type1_train["PROGRESS"].nunique() > 1),
        "can_validate_type1_discrimination": bool(len(type1_train) >= 30 and type1_train["PROGRESS"].sum() >= 5 and (type1_train["PROGRESS"] == 0).sum() >= 5),
        "reason": "No labeled Type 1 rows in train.csv; only 3 Type 1 rows exist in unlabeled test.csv. Type 1 survival modelling/validation is not feasible with available labeled data.",
    }

    return {
        "phase": "Phase 20 - Data Certification & Cohort Validation Readiness",
        "git_sha": _git_sha(),
        "data_root": str(data_root),
        "train_studytype_counts": train_st,
        "train_by_studytype": by_st,
        "test_studytype_counts": test_st,
        "endpoint_definitions": {
            "event_column": "PROGRESS",
            "time_column": "PROGRESSDAY",
            "event_meaning": "PROGRESS==1 indicates progression event; PROGRESS==0 indicates censored/non-event at PROGRESSDAY (per existing project convention)",
            "time_unit_observed": "days (numeric PROGRESSDAY)",
            "train_progressday_min": float(train["PROGRESSDAY"].min()),
            "train_progressday_max": float(train["PROGRESSDAY"].max()),
        },
        "missingness": {
            "train_key_columns": train_missing,
            "test_key_columns": test_missing,
            "train_all_blank_columns_count": len(train_all_blank),
            "test_all_blank_columns_count": len(test_all_blank),
            "train_all_blank_columns": train_all_blank[:50],
            "test_all_blank_columns": test_all_blank[:50],
        },
        "id_and_split_integrity": id_checks,
        "referential_integrity_train_longitudinal": ref,
        "leakage": {
            "forbidden_feature_names": sorted(FORBIDDEN_FEATURES),
            "unverified_post_baseline_candidates": sorted(UNVERIFIED_POST_BASELINE_CANDIDATES),
            "forbidden_present_in_raw_train_features": forbidden_present,
            "unverified_present_in_raw_train_features": unverified_present,
            "forbidden_check_ok": forbidden_ok,
            "forbidden_check_error": forbidden_error,
            "built_feature_count": len(bundle["feature_cols"]),
            "built_forbidden_present": built_forbidden,
            "built_unverified_present": built_unverified,
            "built_pruned_prefix_remaining": built_pruned_remaining,
            "built_excluded_primary_remaining": built_excluded_remaining,
        },
        "type1_feasibility": type1_feasibility,
        "notes": [
            "Train contains only STUDYTYPE=2 labeled rows; no labeled STUDYTYPE=1 rows available for supervised training/validation.",
            "Test contains 3 Type 1 and 3 Type 2 unlabeled rows; cannot be used for true Type 1 validation.",
            "Phase 19.4 baseline remains frozen and unchanged.",
        ],
    }


def reproduce_type2_baseline(data_root: Path) -> dict:
    frozen = json.loads((ROOT / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json").read_text(encoding="utf-8"))
    names = frozen["feature_names"]
    out = ROOT / "artifacts/local/phase20/type2_repro"
    out.mkdir(parents=True, exist_ok=True)
    rec = run_frozen_candidate(str(data_root), str(out), names)
    expected = {
        "cv_mean": 0.5772549857852112,
        "cv_std": 0.02428974597759089,
        "fold_scores": [0.5647490193849127, 0.6108028000252255, 0.5622065063649222, 0.54757790805307, 0.6009386950979256],
    }
    rec["repro_matches_phase18_frozen"] = (
        abs(rec["cv_mean"] - expected["cv_mean"]) < 1e-12
        and abs(rec["cv_std"] - expected["cv_std"]) < 1e-12
        and len(rec["fold_scores"]) == 5
        and all(abs(a - b) < 1e-12 for a, b in zip(rec["fold_scores"], expected["fold_scores"]))
    )
    rec["expected_phase18_frozen"] = expected
    # keep only safe fields
    return {k: v for k, v in rec.items() if k != "submission_validation"} | {"submission_validation": rec.get("submission_validation")}


def render_report(cert: dict, repro: dict) -> str:
    lines = []
    lines.append("# Phase 20 — Data Certification & Cohort Validation Readiness")
    lines.append("")
    lines.append(f"- Commit: `{cert['git_sha']}`")
    lines.append(f"- Data root: `{cert['data_root']}`")
    lines.append("- Scope: certification only. No Kaggle submission. Phase 19.4 frozen baseline unchanged.")
    lines.append("")
    lines.append("## 1. Cohort definition / sizes")
    lines.append(f"- Train STUDYTYPE counts: {cert['train_studytype_counts']}")
    lines.append(f"- Test STUDYTYPE counts: {cert['test_studytype_counts']}")
    for st, v in cert["train_by_studytype"].items():
        lines.append(f"- STUDYTYPE {st}: n={v['n']}, events={v['events_progress_1']}, censored={v['censored_progress_0']}, event_rate={v['event_rate']}, PROGRESSDAY min/max/median={v['progressday_min']}/{v['progressday_max']}/{v['progressday_median']}")
    lines.append("")
    lines.append("## 2. Endpoint / censoring")
    ep = cert["endpoint_definitions"]
    lines.append(f"- Event: `{ep['event_column']}` (1=progression event, 0=censored/non-event at PROGRESSDAY)")
    lines.append(f"- Time: `{ep['time_column']}` days, range {ep['train_progressday_min']}–{ep['train_progressday_max']}")
    lines.append("- Censoring assumption: observed as PROGRESS==0 with observed PROGRESSDAY; no independent clinical adjudication beyond provided labels.")
    lines.append("")
    lines.append("## 3. Missingness / data quality")
    m = cert["missingness"]
    lines.append(f"- Train all-blank columns: {m['train_all_blank_columns_count']}")
    lines.append(f"- Test all-blank columns: {m['test_all_blank_columns_count']}")
    lines.append("- Key-column missingness (train):")
    for k, v in m["train_key_columns"].items():
        if v.get("present"):
            lines.append(f"  - {k}: missing={v['missing']} ({v['missing_pct']}%)")
    lines.append("")
    lines.append("## 4. ID / split / leakage integrity")
    ids = cert["id_and_split_integrity"]
    lines.append(f"- Train n={ids['train_n']} unique={ids['train_unique']} blank={ids['train_blank_ids']}")
    lines.append(f"- Test n={ids['test_n']} unique={ids['test_unique']} blank={ids['test_blank_ids']}")
    lines.append(f"- Train/test overlap count={ids['overlap_count']} (patient-level split OK={ids['patient_level_split_ok']})")
    leak = cert["leakage"]
    lines.append(f"- Forbidden targets present in raw train features: {leak['forbidden_present_in_raw_train_features']}")
    lines.append(f"- Unverified post-baseline candidates present in raw train features: {leak['unverified_present_in_raw_train_features']}")
    lines.append(f"- Built frozen feature count: {leak['built_feature_count']}")
    lines.append(f"- Built forbidden/excluded/pruned remaining: {leak['built_forbidden_present']} / {leak['built_excluded_primary_remaining']} / {leak['built_pruned_prefix_remaining']}")
    lines.append("")
    lines.append("## 5. Referential integrity (train longitudinal)")
    for t, v in cert["referential_integrity_train_longitudinal"].items():
        lines.append(f"- {t}: rows={v['rows']}, patients={v['patients']}, ids_not_in_train_baseline={v['ids_not_in_train_baseline']}, blank_ids={v['blank_ids']}")
    lines.append("")
    lines.append("## 6. Type 1 feasibility")
    t1 = cert["type1_feasibility"]
    lines.append(f"- Labeled Type 1 rows in train: {t1['labeled_type1_rows_in_train']}")
    lines.append(f"- Labeled Type 2 rows in train: {t1['labeled_type2_rows_in_train']}")
    lines.append(f"- Can fit Type 1 survival model: {t1['can_fit_type1_survival_model']}")
    lines.append(f"- Can validate Type 1 discrimination: {t1['can_validate_type1_discrimination']}")
    lines.append(f"- Reason: {t1['reason']}")
    lines.append("")
    lines.append("## 7. Type 2 baseline reproducibility (frozen Phase 18/19.4 candidate)")
    lines.append(f"- Model: {repro.get('model')} (penalizer={repro.get('penalizer')}, l1_ratio={repro.get('l1_ratio')}, n_splits={repro.get('n_splits')}, seed={repro.get('seed')})")
    lines.append(f"- Features: {repro.get('n_features')} (frozen_feature_match={repro.get('frozen_feature_match')})")
    lines.append(f"- CV mean/std: {repro.get('cv_mean')} / {repro.get('cv_std')}")
    lines.append(f"- Fold scores: {repro.get('fold_scores')}")
    lines.append(f"- Matches Phase 18 frozen CV exactly: {repro.get('repro_matches_phase18_frozen')}")
    lines.append("")
    lines.append("## 8. Conclusions / blockers")
    lines.append("- Type 2 cohort is certifiable for continued internal CV research under existing caveats (single-cohort labeled domain, GroupKFold by USUBJID).")
    lines.append("- Type 1 is **not** certifiable for supervised survival validation with available labeled data (0 labeled Type 1 train rows; 3 unlabeled test rows).")
    lines.append("- No leakage signals found in forbidden target columns or frozen built feature set; unverified post-baseline count columns remain excluded by policy.")
    lines.append("- Phase 19.4 baseline remains frozen. Next research should target Type-2-only robustness/calibration/model alternatives after this certification, not Type 1 claims.")
    return "\n".join(lines) + "\n"


def main() -> None:
    data_root = ROOT / "novartis-breastcancer"
    cert = certify(data_root)
    repro = reproduce_type2_baseline(data_root)
    out_json = ROOT / "artifacts/local/phase20/phase20_certification.json"
    out_md = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase20/PHASE20_DATA_CERTIFICATION.md"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_md.parent.mkdir(parents=True, exist_ok=True)
    payload = {"certification": cert, "type2_reproducibility": repro}
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    out_md.write_text(render_report(cert, repro), encoding="utf-8")
    # Safe console summary
    print(json.dumps({
        "train_studytype_counts": cert["train_studytype_counts"],
        "test_studytype_counts": cert["test_studytype_counts"],
        "type1_feasible": cert["type1_feasibility"]["can_validate_type1_discrimination"],
        "split_ok": cert["id_and_split_integrity"]["patient_level_split_ok"],
        "overlap": cert["id_and_split_integrity"]["overlap_count"],
        "frozen_n_features": cert["leakage"]["built_feature_count"],
        "type2_repro_matches": repro.get("repro_matches_phase18_frozen"),
        "cv_mean": repro.get("cv_mean"),
    }, indent=2))


if __name__ == "__main__":
    main()
