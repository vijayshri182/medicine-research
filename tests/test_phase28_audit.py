import json
from pathlib import Path
import numpy as np

from novartis_bc.validation.survival_metrics import _km_survival, ipcw_brier_score

ROOT = Path(__file__).resolve().parents[1]


def test_weighted_km_matches_duplicated_rows():
    t=np.array([10,20,30,40,50,60.]); e=np.array([1,0,1,0,1,0]); w=np.array([2,1,3,1,2,1.])
    t_dup=np.repeat(t,w.astype(int)); e_dup=np.repeat(e,w.astype(int))
    for lt in [False, True]:
        sw=_km_survival(t,e,np.array([5.,10.,25.,30.,60.]),left_limit=lt,weights=w)
        sd=_km_survival(t_dup,e_dup,np.array([5.,10.,25.,30.,60.]),left_limit=lt)
        assert np.max(np.abs(sw-sd)) < 1e-10


def test_weighted_ipcw_matches_duplicated_train_rows():
    rng=np.random.default_rng(3)
    t=rng.exponential(400,size=60); e=(rng.random(60)>0.3).astype(int); w=rng.integers(1,4,size=60).astype(float)
    t_dup=np.repeat(t,w.astype(int)); e_dup=np.repeat(e,w.astype(int))
    eval_t=rng.exponential(400,size=40); eval_e=(rng.random(40)>0.3).astype(int); pred=rng.uniform(0,1,size=40)
    a=ipcw_brier_score(t,e,eval_t,eval_e,pred,365,train_weights=w).brier
    b=ipcw_brier_score(t_dup,e_dup,eval_t,eval_e,pred,365,train_weights=None).brier
    assert abs(a-b) < 1e-10


def test_phase28_audit_artifact_if_present():
    p = ROOT/'artifacts/local/phase28/phase28_bootstrap_audit.json'
    if not p.exists():
        return
    d=json.loads(p.read_text())
    assert abs(d['reference_reproduction']['365'] - (-0.0015821393981787113)) < 1e-9
    assert d['synthetic_checks']['weight_equivalence']['km_weights_vs_duplicated_max_abs_diff'] < 1e-10

