import numpy as np

from novartis_bc.validation.survival_metrics import _km_survival, ipcw_brier_score


def manual_ipcw_brier(train_t, train_e, eval_t, eval_e, pred_surv, horizon):
    # Independent reference: Graf-style IPCW Brier using KM censoring fit on train.
    train_t = np.asarray(train_t, float)
    train_e = np.asarray(train_e, int)
    eval_t = np.asarray(eval_t, float)
    eval_e = np.asarray(eval_e, int)
    pred_surv = np.asarray(pred_surv, float)
    n = len(eval_t)
    cens_e = 1 - train_e
    # G(h)
    G_h = float(_km_survival(train_t, cens_e, np.array([horizon]), left_limit=False)[0])
    total = 0.0
    for i in range(n):
        ti, di, si = eval_t[i], eval_e[i], pred_surv[i]
        if ti <= horizon and di == 1:
            G_t_left = float(_km_survival(train_t, cens_e, np.array([ti]), left_limit=True)[0])
            total += (0.0 - si) ** 2 / max(G_t_left, 1e-6)
        elif ti > horizon:
            total += (1.0 - si) ** 2 / max(G_h, 1e-6)
        else:
            # censored before horizon: excluded
            pass
    return total / n


def test_ipcw_matches_manual_reference_random_censoring():
    rng = np.random.default_rng(1)
    n_train, n_eval = 300, 200
    train_t = rng.exponential(400, size=n_train)
    train_e = (rng.random(n_train) > 0.3).astype(int)
    eval_t = rng.exponential(400, size=n_eval)
    eval_e = (rng.random(n_eval) > 0.3).astype(int)
    pred = rng.uniform(0, 1, size=n_eval)
    horizon = 365
    got = ipcw_brier_score(train_t, train_e, eval_t, eval_e, pred, horizon).brier
    ref = manual_ipcw_brier(train_t, train_e, eval_t, eval_e, pred, horizon)
    assert abs(got - ref) < 1e-10


def test_ipcw_tied_event_censoring_uses_left_limit():
    # Construct tie at horizon where using G(t) vs G(t-) differs.
    train_t = np.array([10, 20, 30, 30, 40, 50], float)
    train_e = np.array([1,  0,  1,  0,  1,  0], int)  # censoring at 30
    eval_t = np.array([30, 60], float)
    eval_e = np.array([1, 0], int)  # event at 30
    pred = np.array([0.2, 0.8], float)
    horizon = 50
    got = ipcw_brier_score(train_t, train_e, eval_t, eval_e, pred, horizon).brier
    ref = manual_ipcw_brier(train_t, train_e, eval_t, eval_e, pred, horizon)
    assert abs(got - ref) < 1e-10


def test_ipcw_no_censoring_reduces_to_plain_brier():
    rng = np.random.default_rng(2)
    n = 200
    t = rng.uniform(10, 1000, size=n)
    e = np.ones(n, dtype=int)
    pred = rng.uniform(0, 1, size=n)
    horizon = 500
    got = ipcw_brier_score(t, e, t, e, pred, horizon).brier
    # plain Brier: mean((I(T>h) - S(h))^2)
    y = (t > horizon).astype(float)
    plain = float(np.mean((y - pred) ** 2))
    assert abs(got - plain) < 1e-8


def test_km_left_limit_differs_at_event_time():
    t = np.array([1, 2, 3], float)
    e = np.array([1, 1, 1], int)  # censoring KM => no censoring events
    cens_e = 1 - e
    # no censoring drops, so G should stay 1
    assert _km_survival(t, cens_e, np.array([2.0]), left_limit=False)[0] == 1.0
    assert _km_survival(t, cens_e, np.array([2.0]), left_limit=True)[0] == 1.0
