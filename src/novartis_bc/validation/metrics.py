"""Survival metrics: Harrell's C-index (concordance)."""
from __future__ import annotations

from typing import Sequence


def harrell_c_index(times, events, preds):
    n = len(times)
    if not (len(events) == n and len(preds) == n):
        raise ValueError("times, events, preds must have equal length")
    conc = 0.0
    ties = 0.0
    permissible = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            if events[i] and events[j]:
                if times[i] < times[j]:
                    permissible += 1
                    if preds[i] > preds[j]:
                        conc += 1
                    elif preds[i] == preds[j]:
                        ties += 1
                elif times[j] < times[i]:
                    permissible += 1
                    if preds[j] > preds[i]:
                        conc += 1
                    elif preds[j] == preds[i]:
                        ties += 1
                else:
                    permissible += 1
                    ties += 1
            elif events[i] and not events[j] and times[i] < times[j]:
                permissible += 1
                if preds[i] > preds[j]:
                    conc += 1
                elif preds[i] == preds[j]:
                    ties += 1
            elif events[j] and not events[i] and times[j] < times[i]:
                permissible += 1
                if preds[j] > preds[i]:
                    conc += 1
                elif preds[j] == preds[i]:
                    ties += 1
    if permissible == 0:
        return 0.5
    return (conc + 0.5 * ties) / permissible


def domain_stratified_c_index(times, events, preds, strata):
    """Official domain-stratified Harrell's C-index.

    Score = 0.5 * C(stratum 1) + 0.5 * C(stratum 2): each study type contributes
    equally (per official Kaggle specification).
    """
    from collections import OrderedDict

    groups = OrderedDict()
    for t, e, p, s in zip(times, events, preds, strata):
        groups.setdefault(s, []).append((t, e, p))

    if not groups:
        return 0.5

    cs = []
    for g in groups.values():
        ts = [x[0] for x in g]
        es = [x[1] for x in g]
        ps = [x[2] for x in g]
        cs.append(harrell_c_index(ts, es, ps))

    if len(cs) == 2:
        return 0.5 * cs[0] + 0.5 * cs[1]
    return sum(cs) / len(cs)