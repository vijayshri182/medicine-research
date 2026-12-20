"""Phase 9 v2: corrected ablation (GroupKFold by patient, seed applied, explicit groups)."""
from __future__ import annotations
import json, os, sys, time, subprocess
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from novartis_bc.pipeline import (PipelineConfig, build_feature_frames, get_cv_splits, prepare_fold, type2_only_c_index)

DATA_ROOT = str(ROOT / "novartis-breastcancer")
OUT = ROOT / "artifacts" / "local" / "phase9"
OUT.mkdir(parents=True, exist_ok=True)
SEED = 42
N_SPLITS = 5

def get_sha():
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(ROOT), capture_output=True, text=True, timeout=10)
        return r.stdout.strip() if r.returncode == 0 else "unknown"
    except Exception:
        return "unknown"

def cox_cv(bundle, feature_cols, seed=SEED, n_splits=N_SPLITS):
    from lifelines import CoxPHFitter
    X_raw = bundle["X_raw"][ [c for c in feature_cols if c in bundle["X_raw"].columns] ].copy()
    feature_cols = list(X_raw.columns)
    y_time, y_event = bundle["y_time"], bundle["y_event"]
    cat_cols = [c for c in feature_cols if c in bundle.get("cat_cols", [])]
    splits = get_cv_splits(bundle["X_raw"], y_event, bundle["groups"], n_splits, seed=seed)
    fold_scores = []; coefs = []
    for tr, va in splits:
        Xtr, Xva = prepare_fold(bundle["X_raw"][feature_cols], tr, va, cat_cols)
        dtr = Xtr.copy(); dtr["PROGRESSDAY"] = y_time[tr]; dtr["PROGRESS"] = y_event[tr]
        m = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
        m.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", show_progress=False)
        pred = m.predict_partial_hazard(Xva).values.ravel()
        fold_scores.append(float(type2_only_c_index(y_time[va].tolist(), y_event[va].tolist(), pred.tolist())))
        coefs.append(m.params_.to_dict())
    # stability
    all_feats = sorted({k for d in coefs for k in d.keys()})
    stability = {}
    for f in all_feats:
        vals = [d.get(f, np.nan) for d in coefs]
        vals = [v for v in vals if np.isfinite(v)]
        if not vals: continue
        signs = [1 if v>0 else (-1 if v<0 else 0) for v in vals]
        stability[f] = {"mean_coef": float(np.mean(vals)), "std_coef": float(np.std(vals)),
                        "sign_consistency": float(max(signs.count(1), signs.count(-1))/len(signs)), "n_folds": len(vals)}
    return {"n_features": len(feature_cols), "fold_scores": fold_scores,
            "cv_mean": float(np.mean(fold_scores)), "cv_std": float(np.std(fold_scores)),
            "coef_stability_top": dict(sorted(stability.items(), key=lambda kv: abs(kv[1]["mean_coef"]), reverse=True)[:15])}

MISSINGNESS_RISK = {"HISTGRAD","RECSTATUS1","RECSTATUS2","RECSTATUS3","META","METALOC1","METALOC2","METALOC3","METALOC4","METALOC5","METALOC6"}

def define_groups(cols):
    groups = {"A_demo_baseline":[], "B_disease_stage_burden_core":[], "B_missingness_risk_proxies":[],
              "C_condition_performance_engineered":[], "D_vitals_longitudinal_engineered":[], "E_ecg_engineered":[],
              "F_prior_history_meds":[], "G_treatment":[], "H_other_baseline_categories":[]}
    for c in cols:
        cl=c.lower()
        if cl.startswith('ecog_'): groups["C_condition_performance_engineered"].append(c)
        elif cl.startswith('vs_') or cl.startswith('qs1') or cl.startswith('qs2'): groups["D_vitals_longitudinal_engineered"].append(c)
        elif cl.startswith('ecg_'): groups["E_ecg_engineered"].append(c)
        elif cl.startswith('prior_'): groups["F_prior_history_meds"].append(c)
        elif cl.startswith('therapy'): groups["G_treatment"].append(c)
        elif c in MISSINGNESS_RISK: groups["B_missingness_risk_proxies"].append(c)
        elif any(x in cl for x in ['stage','meta','loc','histgrad','recstatus']):
            # catch any remaining stage/loc not in explicit proxy set
            groups["B_disease_stage_burden_core"].append(c)
        elif any(x in cl for x in ['age','ethnic','meno','bsl','studytype']):
            groups["A_demo_baseline"].append(c)
        elif any(cl.startswith(p) for p in ['cmatc','mhsoc','mhhlg']): groups["F_prior_history_meds"].append(c)
        elif any(cl.startswith(p) for p in ['saehlg','saesoc','ctchlg','ctcsoc']): groups["H_other_baseline_categories"].append(c)
        else: groups["H_other_baseline_categories"].append(c)
    return groups

def main():
    sha = get_sha()
    # Audit script: explicitly include excluded proxy columns for comparison only.
    base_cfg = PipelineConfig(data_root=DATA_ROOT, mode='baseline', n_splits=N_SPLITS, seed=SEED, include_excluded_for_audit=True)
    final_cfg = PipelineConfig(data_root=DATA_ROOT, mode='final', n_splits=N_SPLITS, seed=SEED, include_excluded_for_audit=True)
    base = build_feature_frames(base_cfg)
    final = build_feature_frames(final_cfg)
    groups = define_groups(final['feature_cols'])
    A=groups['A_demo_baseline']; Bcore=groups['B_disease_stage_burden_core']; Bproxy=groups['B_missingness_risk_proxies']
    B = Bcore + Bproxy
    C=groups['C_condition_performance_engineered']; D=groups['D_vitals_longitudinal_engineered']; E=groups['E_ecg_engineered']
    F=groups['F_prior_history_meds']; G=groups['G_treatment']; H=groups['H_other_baseline_categories']

    experiments = {}
    # reproduce baseline raw twice
    experiments['repro_baseline_raw_v2_run1'] = cox_cv(base, base['feature_cols'])
    experiments['repro_baseline_raw_v2_run2'] = cox_cv(base, base['feature_cols'])
    experiments['repro_baseline_raw_v2_run1']['description'] = 'Baseline raw, GroupKFold by USUBJID, seed=42'
    experiments['repro_baseline_raw_v2_run2']['description'] = 'Reproducibility check (same config)'

    ablations = {
        'A_demo_only': A,
        'B_disease_core_only_no_missingness_proxies': Bcore,
        'B_missingness_risk_proxies_only': Bproxy,
        'A_plus_Bcore_no_proxies': A+Bcore,
        'A_plus_Bcore_plus_Bproxy': A+B,
        'A_Bcore_G_treatment': A+Bcore+G,
        'A_Bcore_G_C_condition': A+Bcore+G+C,
        'A_Bcore_G_C_D_vitals_qs': A+Bcore+G+C+D,
        'A_Bcore_G_C_D_E_ecg': A+Bcore+G+C+D+E,
        'A_Bcore_G_C_D_E_F_history_meds': A+Bcore+G+C+D+E+F,
        'full_all_groups_incl_proxies_and_H': A+B+C+D+E+F+G+H,
        'reduced_clinical_no_H_no_proxies': A+Bcore+C+D+E+F+G,
        'reduced_clinical_no_H_with_proxies': A+B+C+D+E+F+G,
        'baseline_raw_plus_engineered_only': base['feature_cols'] + [c for c in final['feature_cols'] if c not in base['feature_cols']],
    }
    for name, cols in ablations.items():
        cols = list(dict.fromkeys(cols))  # dedupe preserve order
        if name == 'baseline_raw_plus_engineered_only':
            combined = final.copy()
            for c in base['feature_cols']:
                if c not in combined['X_raw'].columns:
                    combined['X_raw'][c]=base['X_raw'][c]; combined['X_test_raw'][c]=base['X_test_raw'][c]
            use_bundle = combined
            use_cols = [c for c in cols if c in combined['X_raw'].columns]
        else:
            use_bundle = final
            use_cols = [c for c in cols if c in final['X_raw'].columns]
        if len(use_cols) < 2:
            experiments[name] = {'error':'too few features','n_features':len(use_cols)}; continue
        print('running', name, len(use_cols))
        experiments[name] = cox_cv(use_bundle, use_cols)
        experiments[name]['description']=name

    ref = experiments['repro_baseline_raw_v2_run1']['fold_scores']
    for name,res in experiments.items():
        if 'fold_scores' in res and not name.startswith('repro_baseline_raw_v2_run2'):
            if name != 'repro_baseline_raw_v2_run1':
                diffs = [a-b for a,b in zip(res['fold_scores'], ref)]
                res['paired_diff_vs_baseline_raw'] = {'per_fold': diffs, 'mean_diff': float(np.mean(diffs))}

    report = {
        'phase': 'Phase 9 v2 - corrected ablation',
        'git_commit_sha': sha,
        'timestamp_utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'config': {'n_splits': N_SPLITS, 'seed': SEED, 'cv': 'GroupKFold by USUBJID', 'model':'CoxPHFitter(penalizer=2.0,l1_ratio=0.0)', 'metric':'type2_only_c_index (Harrell C)'},
        'n_train': int(len(base['train'])), 'n_test': int(len(base['test'])), 'n_events': int(base['y_event'].sum()), 'n_censored': int((1-base['y_event']).sum()),
        'reference_baseline_raw': experiments['repro_baseline_raw_v2_run1'],
        'reproducibility_check_identical': experiments['repro_baseline_raw_v2_run1']['fold_scores']==experiments['repro_baseline_raw_v2_run2']['fold_scores'],
        'group_sizes': {k:len(v) for k,v in groups.items()},
        'group_membership': {k:v for k,v in groups.items()},
        'missingness_risk_proxies': sorted(list(MISSINGNESS_RISK)),
        'experiments': experiments,
        'notes': [
            'Type-2-only. No type-1 validation. No Kaggle. No submission.',
            'GroupKFold by patient USUBJID; seed passed to splitter.',
            'Missingness-risk proxies (HISTGRAD/RECSTATUS/META/METALOC) reported separately.',
            'Associations not causal.'
        ]
    }
    out = OUT / 'phase9_ablation_v2_results.json'
    out.write_text(json.dumps(report, indent=2, default=str), encoding='utf-8')
    print('wrote', out)
    for name,res in experiments.items():
        if 'cv_mean' in res:
            print(name, 'mean=', round(res['cv_mean'],4), 'std=', round(res['cv_std'],4), 'n=', res['n_features'])

if __name__ == '__main__':
    main()
