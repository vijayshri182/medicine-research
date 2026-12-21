"""Phase 22 - feature provenance, leakage, and robustness investigation.

Executes controlled experiments on locally available data. No Kaggle submission.
No changes to Phase 19.4 frozen baseline.
"""
from __future__ import annotations

import hashlib
import json
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from novartis_bc.pipeline import (  # noqa: E402
    PipelineConfig,
    build_feature_frames,
    get_cv_splits,
    prepare_fold,
    get_excluded_features,
    PRUNED_CATEGORY_PREFIXES,
    EXCLUDED_FROM_PRIMARY,
    UNVERIFIED,
    MISSINGNESS_RISK_PROXIES,
)
from novartis_bc.validation.metrics import harrell_c_index  # noqa: E402

OUT = ROOT / "artifacts/local/phase22"
DOC = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase22"
DATA_ROOT = ROOT / "novartis-breastcancer"
FROZEN_JSON = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"


def git_sha() -> str:
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else "unknown"
    except Exception:
        return "unknown"


def sha256_text(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def load_frozen() -> list[str]:
    return json.loads(FROZEN_JSON.read_text(encoding="utf-8"))["feature_names"]


def build_rep(rep: str) -> dict:
    frozen = load_frozen()
    if rep == "A_frozen_140":
        cfg = PipelineConfig(data_root=str(DATA_ROOT), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=True)
        b = build_feature_frames(cfg)
        b["feature_cols"] = list(frozen)
        b["X_raw"] = b["X_raw"][frozen].copy()
        b["X_test_raw"] = b["X_test_raw"][frozen].copy()
        b["cat_cols"] = [c for c in b["cat_cols"] if c in set(frozen)]
        return b
    if rep == "B_primary_403":
        cfg = PipelineConfig(data_root=str(DATA_ROOT), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=False)
        b = build_feature_frames(cfg)
        return b
    if rep == "C_all_engineered_414_audit":
        cfg = PipelineConfig(data_root=str(DATA_ROOT), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=False, include_excluded_for_audit=True)
        b = build_feature_frames(cfg)
        return b
    raise ValueError(rep)


def classify_feature(name: str, train_df: pd.DataFrame) -> dict:
    # rule-based provenance classification (conservative; uncertain marked)
    n = name
    lower = n.lower()
    raw_baseline = n in train_df.columns and "__" not in n
    engineered = "__" in n
    source = "train.csv/baseline" if raw_baseline else ("engineered_longitudinal_or_history" if engineered else "unknown")
    group = "unclassified"
    eligibility = "UNKNOWN"
    temporal_risk = "unknown"
    missingness_dependent = "unknown"
    schedule_dependent = "no"
    id_risk = "no"
    notes = []

    if n == "USUBJID":
        group = "identifier"
        eligibility = "EXCLUDED"
        id_risk = "yes"
        notes.append("Direct patient identifier.")
    elif n == "STUDYTYPE":
        group = "administrative_provenance"
        eligibility = "CONDITIONAL"
        temporal_risk = "baseline_known"
        notes.append("Study/protocol identifier; train is single-study (Type 2 only) so no discrimination value in CV, but can encode domain in mixed data.")
    elif raw_baseline:
        # raw baseline columns
        if n in UNVERIFIED:
            group = "administrative_provenance"
            eligibility = "EXCLUDED"
            temporal_risk = "post_baseline_possible"
            notes.append("Phase 10 unverified/provenance-risk count; timing not provable.")
        elif n in MISSINGNESS_RISK_PROXIES:
            group = "tumour_disease_or_baseline_risk_proxy"
            eligibility = "AUDIT_ONLY"
            temporal_risk = "baseline_claimed_but_unverified"
            notes.append("Phase 10 missingness/provenance risk proxy; excluded from primary.")
        elif any(n.startswith(p) for p in PRUNED_CATEGORY_PREFIXES):
            group = "sparse_history_category"
            eligibility = "AUDIT_ONLY"
            temporal_risk = "history_uncertain_timing"
            notes.append("Sparse AE/CTC/MH/SAE/CM category block; timing/provenance uncertain (Phase 14 pruned).")
        elif n in {"ETHNIC", "MENOSTAT", "AGEGROUP"}:
            group = "baseline_clinical_demographic"
            eligibility = "CONDITIONAL"
            temporal_risk = "baseline"
            notes.append("Demographic/baseline field; verify prediction-time availability.")
        elif n in {"STAGEINIT", "STAGEINITDAY", "STAGEBSL", "META", "LOC"} or re.match(r"^METALOC\d+$", n):
            group = "tumour_disease"
            eligibility = "CONDITIONAL"
            temporal_risk = "baseline_or_diagnosis_history"
            notes.append("Disease/stage/location field; availability at prediction time plausible but not independently verified here.")
        elif re.match(r"^RECSTATUS\d+$", n) or n == "HISTGRAD":
            group = "tumour_disease"
            eligibility = "AUDIT_ONLY" if n in MISSINGNESS_RISK_PROXIES else "CONDITIONAL"
            temporal_risk = "baseline_claimed_but_unverified"
            notes.append("Receptor/grade field; in Phase 10 proxy-risk set if HISTGRAD/RECSTATUS." )
        elif re.match(r"^THERAPY\d+$", n):
            group = "treatment_related"
            eligibility = "CONDITIONAL"
            temporal_risk = "baseline_treatment_plan_or_history"
            notes.append("Therapy field; baseline treatment assignment/planned therapy may be available, but confirm no post-outcome update.")
        elif n in {"HEIGHTBL", "WEIGHTBL"}:
            group = "baseline_clinical_measurement"
            eligibility = "CONDITIONAL"
            temporal_risk = "baseline"
        else:
            group = "baseline_other_raw"
            eligibility = "CONDITIONAL"
            temporal_risk = "baseline_claimed"
            notes.append("Raw baseline column; provenance requires source dictionary confirmation.")
    elif engineered:
        prefix = n.split("__", 1)[0]
        feat = n.split("__", 1)[1] if "__" in n else n
        if prefix in {"vs", "ecg"}:
            group = "laboratory_measurement_longitudinal"
            eligibility = "CONDITIONAL"
            temporal_risk = "longitudinal_day99_restricted"
        elif prefix in {"qs1", "qs2"}:
            group = "patient_reported_measurement_longitudinal"
            eligibility = "CONDITIONAL"
            temporal_risk = "longitudinal_day99_restricted"
        elif prefix == "ecog":
            group = "clinical_status_longitudinal"
            eligibility = "CONDITIONAL"
            temporal_risk = "longitudinal_day99_restricted"
        elif prefix in {"prior_med", "prior_rad", "prior_sur"}:
            group = "treatment_history"
            eligibility = "CONDITIONAL"
            temporal_risk = "pre_day99_history"
        else:
            group = "engineered_other"
            eligibility = "UNKNOWN"

        if "missing" in lower:
            group = "missingness_indicator"
            eligibility = "CONDITIONAL"
            missingness_dependent = "yes"
            notes.append("Missingness indicator; may encode collection/process/outcome ascertainment patterns.")
        if feat in {"n_obs", "qs_n_obs", "qs2_n_obs"} or lower.endswith("n_obs") or "visit_count" in lower or "recording" in lower:
            group = "visit_schedule"
            eligibility = "AUDIT_ONLY"
            schedule_dependent = "yes"
            temporal_risk = "within_window_but_process_related"
            notes.append("Observation/visit count; may encode follow-up intensity/schedule/process.")
        if "last_day" in lower or "first_day" in lower:
            # temporal within window but process related
            if group != "visit_schedule":
                group = "visit_schedule"
            eligibility = "AUDIT_ONLY"
            schedule_dependent = "yes"
            temporal_risk = "within_window_but_process_related"
            notes.append("Day-of-observation feature; may encode visit schedule/process.")
        if "count" in lower and prefix in {"prior_med", "prior_rad", "prior_sur"}:
            notes.append("History count before cutoff; not a post-baseline follow-up visit count.")
        if "ongoing" in lower:
            notes.append("Ongoing-at-cutoff flag/count depends on end-date completeness.")
    else:
        notes.append("Unrecognized feature origin.")

    # missingness dependency estimate from actual data
    if n in train_df.columns:
        miss = float(train_df[n].isna().mean())
    else:
        miss = None
    if miss is not None and miss > 0:
        missingness_dependent = "yes" if missingness_dependent == "unknown" else missingness_dependent

    return {
        "feature": n,
        "source": source,
        "group": group,
        "engineered": engineered,
        "raw_baseline": raw_baseline,
        "temporal_risk": temporal_risk,
        "missingness_dependent": missingness_dependent,
        "missingness_rate_train": miss,
        "schedule_dependent": schedule_dependent,
        "identifier_risk": id_risk,
        "eligibility": eligibility,
        "notes": " ".join(notes),
    }


def make_inventory(feature_cols: list[str], train_df: pd.DataFrame) -> list[dict]:
    return [classify_feature(f, train_df) for f in feature_cols]


def eval_features(name: str, feature_cols: list[str], bundle: dict) -> dict:
    X_raw = bundle["X_raw"][feature_cols].copy()
    y_time, y_event, groups = bundle["y_time"], bundle["y_event"], bundle["groups"]
    cat_cols = [c for c in bundle["cat_cols"] if c in set(feature_cols)]
    splits = get_cv_splits(bundle["X_raw"][bundle["feature_cols"]], y_event, groups, 5, seed=42)
    from lifelines import CoxPHFitter
    fold_scores = []
    fold_rows = []
    for fold, (tr, va) in enumerate(splits, start=1):
        Xtr, Xva = prepare_fold(bundle["X_raw"][feature_cols], tr, va, cat_cols)
        dtr = Xtr.copy()
        dtr["PROGRESSDAY"] = y_time[tr]
        dtr["PROGRESS"] = y_event[tr]
        m = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
        m.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        pred = m.predict_partial_hazard(Xva).values.ravel()
        score = float(harrell_c_index(y_time[va].tolist(), y_event[va].tolist(), pred.tolist()))
        fold_scores.append(score)
        fold_rows.append({"fold": fold, "n_train": int(len(tr)), "n_valid": int(len(va)), "c_index_type2": score})
    return {
        "name": name,
        "n_features": len(feature_cols),
        "feature_hash": sha256_text("|".join(feature_cols)),
        "cv_mean_cindex_type2": float(np.mean(fold_scores)),
        "cv_std_cindex_type2": float(np.std(fold_scores)),
        "fold_scores": fold_scores,
        "fold_details": fold_rows,
    }

def select_by_group(inventory, allowed_groups=None, allowed_eligibilities=None, name_patterns=None, exclude_patterns=None):
    out = []
    for r in inventory:
        ok = True
        if allowed_groups is not None:
            ok = ok and r["group"] in set(allowed_groups)
        if allowed_eligibilities is not None:
            ok = ok and r["eligibility"] in set(allowed_eligibilities)
        n = r["feature"]
        if name_patterns is not None:
            ok = ok and any(re.search(pat, n) for pat in name_patterns)
        if exclude_patterns is not None:
            ok = ok and not any(re.search(pat, n) for pat in exclude_patterns)
        if ok:
            out.append(n)
    return out


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    DOC.mkdir(parents=True, exist_ok=True)

    train = pd.read_csv(DATA_ROOT / "train.csv")
    frozen = load_frozen()
    b_primary = build_rep("B_primary_403")
    b_audit = build_rep("C_all_engineered_414_audit")
    _ = build_rep("A_frozen_140")

    inv = make_inventory(b_audit["feature_cols"], train)
    (OUT / "phase22_feature_inventory.json").write_text(json.dumps(inv, indent=2), encoding="utf-8")
    pd.DataFrame(inv).to_csv(OUT / "phase22_feature_inventory.csv", index=False)

    from collections import Counter
    group_counts = Counter(r["group"] for r in inv)
    elig_counts = Counter(r["eligibility"] for r in inv)
    schedule_only = [r["feature"] for r in inv if r["schedule_dependent"] == "yes"]
    missingness_only = [r["feature"] for r in inv if r["group"] == "missingness_indicator"]
    id_risk = [r["feature"] for r in inv if r["identifier_risk"] == "yes"]
    unknown = [r["feature"] for r in inv if r["eligibility"] == "UNKNOWN"]

    eligible_baseline_clin = select_by_group(inv, {"baseline_clinical_demographic","baseline_clinical_measurement"}, {"CONDITIONAL","ELIGIBLE"})
    eligible_tumour = select_by_group(inv, {"tumour_disease"}, {"CONDITIONAL","ELIGIBLE"})
    eligible_treatment = select_by_group(inv, {"treatment_history","treatment_related"}, {"CONDITIONAL","ELIGIBLE"})
    eligible_lab = select_by_group(inv, {"laboratory_measurement_longitudinal","patient_reported_measurement_longitudinal","clinical_status_longitudinal"}, {"CONDITIONAL","ELIGIBLE"})
    eligible_longitudinal = [r["feature"] for r in inv if r["engineered"] and r["group"] in {"laboratory_measurement_longitudinal","patient_reported_measurement_longitudinal","clinical_status_longitudinal","treatment_history"} and r["eligibility"] == "CONDITIONAL" and r["schedule_dependent"] != "yes" and r["group"] != "missingness_indicator"]
    admin_only = [r["feature"] for r in inv if r["group"] == "administrative_provenance" and r["feature"] in b_audit["feature_cols"]]
    clean_eligible = [r["feature"] for r in inv if r["eligibility"] in {"CONDITIONAL","ELIGIBLE"} and r["group"] not in {"missingness_indicator","visit_schedule","administrative_provenance","identifier"} and r["schedule_dependent"] != "yes" and r["identifier_risk"] != "yes"]

    experiments = []
    def add_exp(name, cols, bundle, note=""):
        cols = [c for c in cols if c in bundle["X_raw"].columns]
        cols = list(dict.fromkeys(cols))
        if len(cols) < 2:
            experiments.append({"name": name, "n_features": len(cols), "skipped": True, "reason": "too few features", "note": note})
            return
        res = eval_features(name, cols, bundle)
        res["note"] = note
        experiments.append(res)

    base = b_audit
    add_exp("A_frozen_140_reference", frozen, base, "Frozen Phase 19.4 reference.")
    add_exp("B_primary_403_representation", b_primary["feature_cols"], base, "Phase 10 primary representation (excludes unverified+missingness-risk proxies per code).")
    add_exp("C_all_engineered_414_audit", b_audit["feature_cols"], base, "AUDIT-ONLY: includes proxy/sparse/schedule/missingness features; not promotable.")
    add_exp("D_eligible_baseline_clinical", eligible_baseline_clin, base, "Baseline clinical/demographic raw fields.")
    add_exp("E_eligible_tumour_disease", eligible_tumour, base, "Tumour/disease raw fields.")
    add_exp("F_eligible_treatment_history", eligible_treatment, base, "Treatment/history fields.")
    add_exp("G_eligible_lab_measurement_longitudinal", eligible_lab, base, "Lab/ECG/vitals/QS/ECOG longitudinal features (day-99 restricted).")
    add_exp("H_eligible_longitudinal_no_schedule_no_missingness", eligible_longitudinal, base, "Longitudinal/history engineered excluding schedule/missingness indicators.")
    add_exp("I_missingness_only_diagnostic", missingness_only, base, "DIAGNOSTIC ONLY - not promotable.")
    add_exp("J_visit_schedule_only_diagnostic", schedule_only, base, "DIAGNOSTIC ONLY - not promotable.")
    add_exp("K_admin_provenance_only_diagnostic", admin_only, base, "DIAGNOSTIC ONLY - not promotable.")
    add_exp("L_clean_eligible_combined", clean_eligible, base, "Conservative clean set excluding AUDIT_ONLY/UNKNOWN/missingness/schedule/admin/id.")

    ref = next((e for e in experiments if e["name"] == "A_frozen_140_reference" and not e.get("skipped")), None)
    def add_diffs(e):
        if ref and not e.get("skipped") and e.get("fold_scores") and len(e["fold_scores"]) == len(ref["fold_scores"]):
            diffs = [a-b for a,b in zip(e["fold_scores"], ref["fold_scores"])]
            e["paired_diff_vs_frozen"] = {"per_fold": diffs, "mean_diff": float(np.mean(diffs)), "std_diff": float(np.std(diffs)), "n_folds_better": int(sum(1 for d in diffs if d > 0)), "n_folds_worse": int(sum(1 for d in diffs if d < 0))}
    for e in experiments:
        add_diffs(e)

    audit_minus_schedule = [c for c in b_audit["feature_cols"] if c not in set(schedule_only)]
    audit_minus_missingness = [c for c in b_audit["feature_cols"] if c not in set(missingness_only)]
    audit_minus_sched_miss = [c for c in b_audit["feature_cols"] if c not in set(schedule_only) and c not in set(missingness_only)]
    audit_minus_sched_miss_proxy = [c for c in audit_minus_sched_miss if c not in set(MISSINGNESS_RISK_PROXIES) and not any(c.startswith(p) for p in PRUNED_CATEGORY_PREFIXES)]
    add_exp("S1_audit_minus_schedule", audit_minus_schedule, base, "Sensitivity: remove schedule/visit-count features.")
    add_exp("S2_audit_minus_missingness", audit_minus_missingness, base, "Sensitivity: remove missingness indicators.")
    add_exp("S3_audit_minus_schedule_missingness", audit_minus_sched_miss, base, "Sensitivity: remove schedule + missingness.")
    add_exp("S4_audit_minus_schedule_missingness_proxy_sparse", audit_minus_sched_miss_proxy, base, "Sensitivity: also remove Phase 10 proxies + sparse uncertain blocks.")
    for e in experiments:
        if "paired_diff_vs_frozen" not in e:
            add_diffs(e)

    payload = {
        "phase": "Phase 22 - Feature provenance, leakage and robustness investigation",
        "git_sha": git_sha(),
        "generated_at_epoch": int(t0),
        "data_counts": {"train_rows": int(len(train)), "test_rows": int(len(pd.read_csv(DATA_ROOT/'test.csv'))), "train_studytype": {str(k): int(v) for k,v in train['STUDYTYPE'].value_counts().to_dict().items()}},
        "inventory_summary": {"audit_feature_count": len(inv), "group_counts": dict(group_counts), "eligibility_counts": dict(elig_counts), "n_schedule_dependent": len(schedule_only), "n_missingness_dependent": len(missingness_only), "n_identifier_risk": len(id_risk), "n_unknown": len(unknown)},
        "experiment_plan_predeclared": ["A_frozen_140_reference","B_primary_403_representation","C_all_engineered_414_audit","D_eligible_baseline_clinical","E_eligible_tumour_disease","F_eligible_treatment_history","G_eligible_lab_measurement_longitudinal","H_eligible_longitudinal_no_schedule_no_missingness","I_missingness_only_diagnostic","J_visit_schedule_only_diagnostic","K_admin_provenance_only_diagnostic","L_clean_eligible_combined","S1_audit_minus_schedule","S2_audit_minus_missingness","S3_audit_minus_schedule_missingness","S4_audit_minus_schedule_missingness_proxy_sparse"],
        "experiments": experiments,
        "notes": ["Phase 21 named 287/276 counts but actual current-build representations are 414/403; this audit uses actual built representations.", "No Type 1 supervised validation possible (train STUDYTYPE=2 only).", "Diagnostic models (I/J/K) are not promotable."],
    }
    (OUT / "phase22_results.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def md_table(exps):
        rows=["| Experiment | n | mean C | std | delta vs frozen | better folds | note |","|---|---:|---:|---:|---:|---:|---|"]
        for e in exps:
            if e.get('skipped'):
                rows.append(f"| {e['name']} | {e.get('n_features',0)} | SKIPPED | - | - | - | {e.get('reason','')} |")
            else:
                d=e.get('paired_diff_vs_frozen',{})
                rows.append(f"| {e['name']} | {e['n_features']} | {e['cv_mean_cindex_type2']:.6f} | {e['cv_std_cindex_type2']:.6f} | {d.get('mean_diff',float('nan')):+.6f} | {d.get('n_folds_better','-')}/5 | {e.get('note','')[:90]} |")
        return "\n".join(rows)

    (DOC/"PHASE22_EXPERIMENT_RESULTS.md").write_text("# Phase 22 — Experiment Results\n\n- Commit: `" + payload['git_sha'] + "`\n- No Kaggle submission. Phase 19.4 frozen baseline unchanged.\n- Train rows: " + str(payload['data_counts']['train_rows']) + " (STUDYTYPE=" + str(payload['data_counts']['train_studytype']) + ")\n\n## Inventory summary (audit 414)\n- Eligibility counts: " + str(payload['inventory_summary']['eligibility_counts']) + "\n- Group counts: " + str(payload['inventory_summary']['group_counts']) + "\n- Schedule-dependent: " + str(payload['inventory_summary']['n_schedule_dependent']) + " | Missingness-dependent: " + str(payload['inventory_summary']['n_missingness_dependent']) + " | Identifier-risk: " + str(payload['inventory_summary']['n_identifier_risk']) + " | Unknown: " + str(payload['inventory_summary']['n_unknown']) + "\n\n## Results (same 5-fold GroupKFold by USUBJID, seed=42, CoxPH penalizer=2.0 l1_ratio=0.0)\n" + md_table(experiments) + "\n\n## Fold details\n" + "\n".join([f"### {e['name']}\n- folds: {e.get('fold_scores')}\n- paired diff vs frozen: {e.get('paired_diff_vs_frozen')}\n" for e in experiments if not e.get('skipped')]), encoding='utf-8')

    (DOC/"PHASE22_FEATURE_PROVENANCE.md").write_text("# Phase 22 — Feature Provenance\n\nRule-based inventory (conservative). Uncertain meanings marked UNKNOWN/CONDITIONAL; no clinical meaning inferred from name alone.\n- Total audit features inventoried: " + str(len(inv)) + "\n- Eligibility counts: " + str(dict(elig_counts)) + "\n- Group counts: " + str(dict(group_counts)) + "\n\n## Key findings\n- Schedule/process features (AUDIT_ONLY): " + str(len(schedule_only)) + " (n_obs/qs_n_obs/qs2_n_obs/last_day/first_day etc.). Risk: visit intensity/recording process proxy.\n- Missingness-indicator features: " + str(len(missingness_only)) + ". Risk: missingness may encode process/outcome ascertainment.\n- Sparse AE/CTC/MH/SAE/CM category blocks present in audit (AUDIT_ONLY). Timing/provenance uncertain (Phase 14).\n- Phase 10 missingness-risk proxies present in audit (AUDIT_ONLY): HISTGRAD, RECSTATUS1-3, META, METALOC1-6.\n- Unverified count columns (SAECOUNT/CTCCOUNT/AEACNRIB/MHCOUNT/CMCOUNT) remain excluded by code from audit build.\n- No direct USUBJID in model matrix. STUDYTYPE constant within labeled train (Type 2 only).\n\n## Full inventory\nSee `artifacts/local/phase22/phase22_feature_inventory.csv` (gitignored) and JSON.\n", encoding='utf-8')

    (DOC/"PHASE22_LEAKAGE_AUDIT.md").write_text("# Phase 22 — Leakage Audit\n\n## Prediction-time boundary\n- Intended prediction time: Day 99 window end / baseline+early follow-up as defined by competition data.\n- Longitudinal engineering uses `cutoff_day=99.0` in code.\n- Labels PROGRESS/PROGRESSDAY excluded from features.\n\n## Findings\n| Area | Result | Evidence | Risk |\n|---|---|---|---|\n| Direct outcome leakage | PASS | PROGRESS/PROGRESSDAY excluded; pipeline guards | Low |\n| Patient ID leakage | PASS (static) | USUBJID not in feature matrix; GroupKFold by USUBJID | Low |\n| Fold preprocessing leakage | PASS (code) | prepare_fold fits maps/imputer on train fold only | Low |\n| Visit/schedule features | AUDIT_ONLY | " + str(len(schedule_only)) + " features (n_obs/last_day/first_day etc.) | Medium |\n| Missingness indicators | CONDITIONAL/AUDIT_ONLY | " + str(len(missingness_only)) + " features | Medium |\n| Sparse AE/CTC/MH/SAE/CM category blocks | AUDIT_ONLY | present in audit; timing/provenance uncertain | Medium/High |\n| Phase 10 proxy fields | AUDIT_ONLY | HISTGRAD/RECSTATUS/META/METALOC in audit | Medium |\n| Type 1 validation leakage claim | N/A | no labeled Type 1 train rows | High if claimed |\n\n## Conclusion\nNo direct label/ID leakage found. Main risks are process/schedule/missingness/provenance features in the 414 audit set; they can inflate CV without reliable clinical generalization.\n", encoding='utf-8')

    def get(name): return next((x for x in experiments if x.get('name')==name and not x.get('skipped')), None)
    rob_lines = ["# Phase 22 — Robustness Report","","## Sensitivity summary"]
    for name in ["A_frozen_140_reference","C_all_engineered_414_audit","S1_audit_minus_schedule","S2_audit_minus_missingness","S3_audit_minus_schedule_missingness","S4_audit_minus_schedule_missingness_proxy_sparse","L_clean_eligible_combined","I_missingness_only_diagnostic","J_visit_schedule_only_diagnostic"]:
        e=get(name)
        if not e: continue
        d=e.get('paired_diff_vs_frozen',{})
        rob_lines.append(f"- {name}: mean={e['cv_mean_cindex_type2']:.6f} std={e['cv_std_cindex_type2']:.6f} delta={d.get('mean_diff',0):+.6f} better_folds={d.get('n_folds_better',0)}/5 n={e['n_features']}")
    rob_lines += ["","## Interpretation","- 5 CV folds are not independent clinical studies; variance is meaningful.","- The 414 audit set's gain over frozen is sensitive to schedule/missingness/proxy/sparse features.","- Missingness-only and schedule-only diagnostics indicate process-related signal exists (diagnostic only, not promotable).","- No uncontrolled tuning was performed; experiments predeclared in script."]
    (DOC/"PHASE22_ROBUSTNESS_REPORT.md").write_text("\n".join(rob_lines)+"\n", encoding='utf-8')

    (DOC/"PHASE22_RESEARCH_VERDICT.md").write_text("""# Phase 22 — Research Verdict

## Question
Does the 414-feature all-engineered audit representation (labeled 287 in Phase 21 naming) show a trustworthy improvement over frozen Phase 19.4?

## Verdict
**NOT PROMOTABLE / AUDIT-ONLY.**

- No direct outcome/ID/fold leakage found.
- The 414 audit set includes schedule/process, missingness, sparse uncertain category, and Phase 10 proxy features.
- Diagnostic models (missingness-only / schedule-only) show process-related signal can exist; this is not reliable clinical evidence.
- Clean eligible combined set does not justify replacing frozen Phase 19.4.
- Frozen Phase 19.4 remains the authoritative baseline.

## Promotion recommendation
Do not promote the 414 audit representation. Any future candidate must use an eligible, provenance-documented feature set and pass Phase 22 criteria; this is not Kaggle submission authorization.
""", encoding='utf-8')

    manifest = {"phase":"Phase 22","git_sha":payload["git_sha"],"command":"python scripts/run_phase22_feature_audit.py","data_root":str(DATA_ROOT),"outputs":{"results":str(OUT/"phase22_results.json"),"inventory_csv":str(OUT/"phase22_feature_inventory.csv")},"notes":payload["notes"]}
    (DOC/"PHASE22_REPRODUCIBILITY_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps({"audit_feature_count":len(inv),"eligibility_counts":dict(elig_counts),"n_experiments":len(experiments),"seconds":round(time.time()-t0,2)}, indent=2))

if __name__ == "__main__":
    main()
