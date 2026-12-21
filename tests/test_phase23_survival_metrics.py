import numpy as np

from novartis_bc.validation.survival_metrics import ipcw_brier_score


def test_ipcw_brier_perfect_prediction_synthetic():
    # synthetic: no censoring before horizon, everyone with event before horizon predicted S=0, everyone beyond predicted S=1
    rng = np.random.default_rng(42)
    n = 200
    time = rng.uniform(10, 1000, size=n)
    event = np.ones(n, dtype=int)  # all events
    horizon = 365
    pred_surv = np.where(time > horizon, 1.0, 0.0)
    res = ipcw_brier_score(time, event, time, event, pred_surv, horizon)
    assert res.brier < 0.01
    assert res.n == n
    assert res.supported is True


def test_ipcw_brier_worse_than_good():
    rng = np.random.default_rng(0)
    n = 300
    time = rng.uniform(10, 1000, size=n)
    event = (rng.random(n) > 0.2).astype(int)  # some censored
    horizon = 365
    good = np.where(time > horizon, 0.9, 0.1)
    bad = 1.0 - good
    r_good = ipcw_brier_score(time, event, time, event, good, horizon)
    r_bad = ipcw_brier_score(time, event, time, event, bad, horizon)
    assert r_good.brier < r_bad.brier
    assert np.isfinite(r_good.brier)


def test_ipcw_brier_empty_unsupported():
    res = ipcw_brier_score([1,2], [1,1], [], [], [], 10)
    assert not res.supported
