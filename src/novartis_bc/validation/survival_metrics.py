"""Censoring-aware survival evaluation utilities (research use only).

Implements IPCW Brier score at fixed horizons using Kaplan-Meier censoring estimates
fit on training-fold data only. Designed for small-sample internal CV; not clinical validation.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np


@dataclass
class BrierResult:
    horizon: float
    brier: float
    n: int
    n_events_before: int
    n_censored_before: int
    n_at_risk_at: int
    ipcw_min: float
    ipcw_max: float
    supported: bool
    reason: str | None = None


def _km_survival(times: np.ndarray, events: np.ndarray, eval_times: np.ndarray) -> np.ndarray:
    """KM survival estimate P(T > t) for event indicator (1=event)."""
    order = np.argsort(times)
    t = times[order]
    e = events[order].astype(float)
    uniq = np.unique(t)
    surv = 1.0
    n = len(t)
    out = {}
    for ut in uniq:
        d = float(((t == ut) & (e == 1)).sum())
        c = float(((t == ut) & (e == 0)).sum())
        n_at_risk = n
        if n_at_risk > 0:
            surv = surv * (1.0 - d / n_at_risk)
        n -= (d + c)
        out[float(ut)] = surv
    # step function: S(t) = value at last ut <= t
    res = np.ones(len(eval_times), dtype=float)
    keys = np.array(sorted(out.keys()), dtype=float)
    vals = np.array([out[k] for k in keys], dtype=float)
    for i, et in enumerate(eval_times):
        idx = np.searchsorted(keys, et, side="right") - 1
        if idx >= 0:
            res[i] = vals[idx]
    return np.clip(res, 1e-9, 1.0)


def ipcw_brier_score(
    train_time: Sequence[float],
    train_event: Sequence[int],
    eval_time: Sequence[float],
    eval_event: Sequence[int],
    pred_surv_at_horizon: Sequence[float],
    horizon: float,
) -> BrierResult:
    """IPCW Brier score at a fixed horizon.

    pred_surv_at_horizon is predicted S(horizon|x) in [0,1] (higher = lower risk / survives longer).
    Censoring model G(t)=P(C>t) is fit on training fold only.
    """
    tt = np.asarray(train_time, dtype=float)
    te = np.asarray(train_event, dtype=int)
    et = np.asarray(eval_time, dtype=float)
    ee = np.asarray(eval_event, dtype=int)
    ps = np.clip(np.asarray(pred_surv_at_horizon, dtype=float), 0.0, 1.0)
    if not (len(et) == len(ee) == len(ps)):
        raise ValueError("eval arrays must have same length")

    n = len(et)
    n_events_before = int(((ee == 1) & (et <= horizon)).sum())
    n_censored_before = int(((ee == 0) & (et <= horizon)).sum())
    n_at_risk_at = int((et >= horizon).sum())
    if n == 0:
        return BrierResult(horizon, float("nan"), 0, 0, 0, 0, float("nan"), float("nan"), False, "empty eval set")

    # Censoring KM fit on training fold: event indicator is "censored" (1-event)
    cens_event = 1 - te
    # Need G(t_i) for events before horizon and G(horizon) for those beyond horizon
    eval_points = np.concatenate([et, np.array([horizon])])
    g_vals = _km_survival(tt, cens_event, eval_points)
    g_at_times = np.clip(g_vals[: len(et)], 1e-6, 1.0)
    g_at_h = float(np.clip(g_vals[-1], 1e-6, 1.0))

    # IPCW weights
    weights = np.zeros(n, dtype=float)
    y = np.zeros(n, dtype=float)  # observed status at horizon: 1 if event before horizon
    # Case 1: event before or at horizon -> contributes (1 - S(h))^2 / G(T_i)
    mask_event = (ee == 1) & (et <= horizon)
    weights[mask_event] = 1.0 / g_at_times[mask_event]
    y[mask_event] = 1.0  # event occurred
    # Case 2: observed beyond horizon -> contributes (0 - S(h)? ) actually Brier: (I(T>h) - S(h))^2
    mask_beyond = et > horizon
    weights[mask_beyond] = 1.0 / g_at_h
    y[mask_beyond] = 0.0  # no event by horizon
    # Case 3: censored before horizon -> excluded
    mask_cens_before = (ee == 0) & (et <= horizon)
    # weights remain 0

    included = mask_event | mask_beyond
    if included.sum() == 0:
        return BrierResult(horizon, float("nan"), n, n_events_before, n_censored_before, n_at_risk_at, float("nan"), float("nan"), False, "no evaluable observations at horizon")

    # Brier: mean weighted squared error between I(T>h) indicator-as-survival and predicted survival
    # Standard: BS = 1/n * sum ( (0 - S(h))^2*I(T<=h,delta=1)/G(T) + (1-S(h))^2*I(T>h)/G(h) )
    sq = np.zeros(n, dtype=float)
    sq[mask_event] = (0.0 - ps[mask_event]) ** 2
    sq[mask_beyond] = (1.0 - ps[mask_beyond]) ** 2
    brier = float(np.sum(weights * sq) / n)

    supported = n_at_risk_at >= 20 and n_events_before >= 10 and g_at_h >= 0.05
    reason = None
    if not supported:
        reason = f"low support or unstable censoring weight (at_risk_at={n_at_risk_at}, events_before={n_events_before}, G(h)={g_at_h:.3f})"
    return BrierResult(horizon, brier, n, n_events_before, n_censored_before, n_at_risk_at, float(np.min(weights[included])), float(np.max(weights[included])), supported, reason)
