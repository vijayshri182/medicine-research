"""Phase 28 - audit of Phase 27 bootstrap + corrected IPCW weighting check.

No model changes. No Kaggle submission. No package installs.
"""
from __future__ import annotations
import json, sys, time, math
from pathlib import Path
import numpy as np, pandas as pd
from lifelines import CoxPHFitter, KaplanMeierFitter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from novartis_bc.pipeline import PipelineConfig, build_feature_frames, get_cv_splits, prepare_fold
from novartis_bc.validation.survival_metrics import ipcw_brier_score, _km_survival

DATA = ROOT / "novartis-breastcancer"
OUT = ROOT / "artifacts/local/phase28"
FROZEN_JSON = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"


def fit_prep(X_raw, tr_idx, va_idx, cat_cols):
    return prepare_fold(X_raw, tr_idx, va_idx, cat_cols)


def run_replicate(X_raw, y_time, y_event, cat_cols, horizons, rng, *, weight_ipcw=True):
    n = len(X_raw)
    samp = rng.integers(0, n, size=n)
    uniq, counts = np.unique(samp, return_counts=True)
    inbag = uniq
    weights = counts.astype(float)
    oob_mask = np.ones(n, dtype=bool)
    oob_mask[inbag] = False
    oob = np.where(oob_mask)[0]
    if len(oob) < 50 or len(inbag) < 100:
        return None, "too_small_split"
    assert len(set(inbag.tolist()) & set(oob.tolist())) == 0
    # check multiplicities
    assert weights.sum() == n
    Xtr, Xva = fit_prep(X_raw, inbag, oob, cat_cols)
    dtr = Xtr.copy(); dtr["PROGRESSDAY"]=y_time[inbag]; dtr["PROGRESS"]=y_event[inbag]; dtr["_w"]=weights
    cox = CoxPHFitter(penalizer=2.0, l1_ratio=0.0)
    cox.fit(dtr, duration_col="PROGRESSDAY", event_col="PROGRESS", weights_col="_w", show_progress=False)
    km = KaplanMeierFitter(); km.fit(y_time[inbag], event_observed=y_event[inbag], weights=weights)
    surv_df = cox.predict_survival_function(Xva, times=horizons)
    res = {"n_inbag_unique": int(len(inbag)), "n_oob": int(len(oob)), "oob_events": int(y_event[oob].sum()), "oob_censored": int((y_event[oob]==0).sum()), "weight_sum": float(weights.sum()), "max_weight": int(weights.max())}
    tw = weights if weight_ipcw else None
    for h in horizons:
        cox_surv = surv_df.loc[h].values.astype(float)
        km_surv = np.full(len(oob), float(km.predict(h)))
        bcox = ipcw_brier_score(y_time[inbag], y_event[inbag], y_time[oob], y_event[oob], cox_surv, float(h), train_weights=tw)
        bkm = ipcw_brier_score(y_time[inbag], y_event[inbag], y_time[oob], y_event[oob], km_surv, float(h), train_weights=tw)
        res[f"delta_{h}"] = bcox.brier - bkm.brier
        res[f"cox_{h}"] = bcox.brier
        res[f"km_{h}"] = bkm.brier
        res[f"g_h_{h}"] = bcox.ipcw_min  # not g_h but gives info; we'll compute separately
    # also compute G(h) values
    cens_e = 1 - y_event[inbag]
    for h in horizons:
        res[f"Gh_unweighted_{h}"] = float(_km_survival(y_time[inbag].astype(float), cens_e.astype(int), np.array([float(h)]), left_limit=False)[0])
        res[f"Gh_weighted_{h}"] = float(_km_survival(y_time[inbag].astype(float), cens_e.astype(int), np.array([float(h)]), left_limit=False, weights=weights)[0])
    return res, None


def synthetic_weight_equivalence_check():
    # KM with weights should equal KM with duplicated rows
    rng = np.random.default_rng(0)
    t = np.array([10,20,30,40,50,60.], float)
    e = np.array([1,0,1,0,1,0], int)
    w = np.array([2,1,3,1,2,1], float)
    t_dup = np.repeat(t, w.astype(int))
    e_dup = np.repeat(e, w.astype(int))
    km_w = KaplanMeierFitter(); km_w.fit(t, event_observed=e, weights=w)
    km_d = KaplanMeierFitter(); km_d.fit(t_dup, event_observed=e_dup)
    times = [15,30,45,60]
    sw = [float(km_w.predict(x)) for x in times]
    sd = [float(km_d.predict(x)) for x in times]
    # Cox weights vs duplicated rows
    df = pd.DataFrame({"t":t,"e":e,"x":[0.1,-0.2,0.3,-0.1,0.2,-0.3],"w":w})
    df_dup = pd.DataFrame({"t":t_dup,"e":e_dup,"x":np.repeat(df["x"].values,w.astype(int))})
    cox_w = CoxPHFitter(penalizer=0.0).fit(df[["t","e","x","w"]], duration_col="t", event_col="e", weights_col="w", show_progress=False)
    cox_d = CoxPHFitter(penalizer=0.0).fit(df_dup[["t","e","x"]], duration_col="t", event_col="e", show_progress=False)
    # compare linear predictor on a test point
    test = pd.DataFrame({"x":[0.15,-0.25]})
    lp_w = cox_w.predict_log_partial_hazard(test).values.ravel().tolist()
    lp_d = cox_d.predict_log_partial_hazard(test).values.ravel().tolist()
    return {
        "km_weights_vs_duplicated_max_abs_diff": max(abs(a-b) for a,b in zip(sw,sd)),
        "cox_logpartialhazard_weights_vs_duplicated_max_abs_diff": max(abs(a-b) for a,b in zip(lp_w,lp_d)),
        "km_weights": sw, "km_duplicated": sd, "cox_lp_weights": lp_w, "cox_lp_duplicated": lp_d,
    }


def synthetic_ipcw_edge_cases():
    cases = {}
    # no censoring
    t=np.array([10,20,30,40,50.]); e=np.array([1,1,1,1,1])
    pred=np.array([0.8,0.6,0.4,0.2,0.1])
    r=ipcw_brier_score(t,e,t,e,pred,25)
    y=(t>25).astype(float); plain=float(np.mean((y-pred)**2))
    cases["no_censoring_matches_plain"] = abs(r.brier-plain)
    # all censored before horizon -> unsupported
    t2=np.array([10,20,30.]); e2=np.array([0,0,0]); pred2=np.array([0.5,0.5,0.5])
    r2=ipcw_brier_score(t2,np.array([0,0,0]),t2,e2,pred2,50)
    cases["all_censored_before_horizon_supported"] = r2.supported
    cases["all_censored_before_horizon_reason"] = r2.reason
    # tied event/censoring
    train_t=np.array([10,20,30,30,40,50.]); train_e=np.array([1,0,1,0,1,0])
    eval_t=np.array([30,60.]); eval_e=np.array([1,0]); pred=np.array([0.2,0.8])
    r3=ipcw_brier_score(train_t,train_e,eval_t,eval_e,pred,50)
    # manual
    cens=1-train_e
    G30l=float(_km_survival(train_t,cens,np.array([30.]),left_limit=True)[0])
    G50=float(_km_survival(train_t,cens,np.array([50.]),left_limit=False)[0])
    manual=((0-0.2)**2/max(G30l,1e-6) + (1-0.8)**2/max(G50,1e-6))/2
    cases["tied_event_censoring_abs_diff"] = abs(r3.brier-manual)
    # weighted vs duplicated KM survival
    tw=np.array([10,20,30,40.]); ew=np.array([1,0,1,0]); ww=np.array([2,1,3,1.])
    td=np.repeat(tw,ww.astype(int)); ed=np.repeat(ew,ww.astype(int))
    sw=_km_survival(tw,ew,np.array([25.,35.]),weights=ww)
    sd=_km_survival(td,ed,np.array([25.,35.]))
    cases["weighted_km_matches_duplicated_max_abs_diff"] = float(np.max(np.abs(sw-sd)))
    return cases


def main():
    t0=time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    frozen=json.loads(FROZEN_JSON.read_text(encoding="utf-8"))["feature_names"]
    cfg=PipelineConfig(data_root=str(DATA), out_dir=str(OUT), n_splits=5, seed=42, mode="final", prune_uncertain_categories=True)
    b=build_feature_frames(cfg); b["feature_cols"]=list(frozen); b["X_raw"]=b["X_raw"][frozen].copy(); b["cat_cols"]=[c for c in b["cat_cols"] if c in set(frozen)]
    X_raw,y_time,y_event,groups=b["X_raw"],b["y_time"],b["y_event"],b["groups"]
    horizons=[365,730]

    # reference
    splits=get_cv_splits(X_raw,y_event,groups,5,seed=42)
    ref={str(h):[] for h in horizons}
    for tr,va in splits:
        Xtr,Xva=prepare_fold(X_raw,tr,va,b["cat_cols"])
        dtr=Xtr.copy(); dtr["PROGRESSDAY"]=y_time[tr]; dtr["PROGRESS"]=y_event[tr]
        cox=CoxPHFitter(penalizer=2.0,l1_ratio=0.0); cox.fit(dtr,duration_col="PROGRESSDAY",event_col="PROGRESS",show_progress=False)
        km=KaplanMeierFitter(); km.fit(y_time[tr],event_observed=y_event[tr])
        surv_df=cox.predict_survival_function(Xva,times=horizons)
        for h in horizons:
            cox_surv=surv_df.loc[h].values.astype(float); km_surv=np.full(len(va), float(km.predict(h)))
            ref[str(h)].append(ipcw_brier_score(y_time[tr],y_event[tr],y_time[va],y_event[va],cox_surv,float(h)).brier - ipcw_brier_score(y_time[tr],y_event[tr],y_time[va],y_event[va],km_surv,float(h)).brier)
    ref_summary={h:float(np.mean(v)) for h,v in ref.items()}

    # small pilot comparing unweighted-ipcw vs weighted-ipcw
    rng=np.random.default_rng(42)
    n_pilot=30
    rows_a=[]; rows_b=[]; fails=[]
    for i in range(n_pilot):
        # use same replicate sampling by copying rng state via seed per rep
        # easier: generate sample indices once
        pass
    # deterministic paired comparison
    rng=np.random.default_rng(42)
    for i in range(n_pilot):
        # we need same sample for A and B; run_replicate consumes rng, so draw sample manually
        n=len(X_raw)
        samp=rng.integers(0,n,size=n)
        # replicate A (original logic): unweighted IPCW
        uniq,counts=np.unique(samp,return_counts=True); inbag=uniq; weights=counts.astype(float)
        oob=np.where(~np.isin(np.arange(n),inbag))[0]
        assert len(set(inbag.tolist())&set(oob.tolist()))==0
        Xtr,Xva=fit_prep(X_raw,inbag,oob,b["cat_cols"])
        dtr=Xtr.copy(); dtr["PROGRESSDAY"]=y_time[inbag]; dtr["PROGRESS"]=y_event[inbag]; dtr["_w"]=weights
        cox=CoxPHFitter(penalizer=2.0,l1_ratio=0.0); cox.fit(dtr,duration_col="PROGRESSDAY",event_col="PROGRESS",weights_col="_w",show_progress=False)
        km=KaplanMeierFitter(); km.fit(y_time[inbag],event_observed=y_event[inbag],weights=weights)
        surv_df=cox.predict_survival_function(Xva,times=horizons)
        for h in horizons:
            cox_surv=surv_df.loc[h].values.astype(float); km_surv=np.full(len(oob), float(km.predict(h)))
            bcox_u=ipcw_brier_score(y_time[inbag],y_event[inbag],y_time[oob],y_event[oob],cox_surv,float(h),train_weights=None)
            bkm_u=ipcw_brier_score(y_time[inbag],y_event[inbag],y_time[oob],y_event[oob],km_surv,float(h),train_weights=None)
            bcox_w=ipcw_brier_score(y_time[inbag],y_event[inbag],y_time[oob],y_event[oob],cox_surv,float(h),train_weights=weights)
            bkm_w=ipcw_brier_score(y_time[inbag],y_event[inbag],y_time[oob],y_event[oob],km_surv,float(h),train_weights=weights)
            rows_a.append({"rep":i,"h":h,"delta":bcox_u.brier-bkm_u.brier,"cox":bcox_u.brier,"km":bkm_u.brier})
            rows_b.append({"rep":i,"h":h,"delta":bcox_w.brier-bkm_w.brier,"cox":bcox_w.brier,"km":bkm_w.brier})
    comp={}
    for h in horizons:
        da=np.array([r["delta"] for r in rows_a if r["h"]==h])
        db=np.array([r["delta"] for r in rows_b if r["h"]==h])
        comp[str(h)]={"n":int(len(da)),"mean_delta_unweighted_ipcw":float(np.mean(da)),"mean_delta_weighted_ipcw":float(np.mean(db)),"mean_abs_diff":float(np.mean(np.abs(da-db))),"max_abs_diff":float(np.max(np.abs(da-db)))}

    synth = {"weight_equivalence": synthetic_weight_equivalence_check(), "ipcw_edge_cases": synthetic_ipcw_edge_cases()}
    payload={"phase":"Phase 28 bootstrap audit","reference_reproduction":ref_summary,"comparison_unweighted_vs_weighted_ipcw_30rep":comp,"synthetic_checks":synth,"runtime_seconds":round(time.time()-t0,2),
             "audit_findings":{"oob_overlap":"none by construction (asserted)","preprocessing_weights":"unweighted (mismatch documented)","ipcw_censoring_weights":"original Phase 27 used unweighted train censoring KM; corrected option available","cox_km_model_weights":"weighted (lifelines weights_col/weights)"}}
    (OUT/"phase28_bootstrap_audit.json").write_text(json.dumps(payload,indent=2),encoding="utf-8")
    print(json.dumps({"ref":ref_summary,"comp":comp,"synth_ok":synth["weight_equivalence"]["km_weights_vs_duplicated_max_abs_diff"]<1e-10},indent=2))
    print("RUNTIME",payload["runtime_seconds"])

if __name__=='__main__':
    main()
