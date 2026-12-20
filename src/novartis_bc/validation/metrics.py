"""Survival metrics: Harrell's C-index (concordance)."""
from __future__ import annotations

from typing import Sequence


class MetricInputError(ValueError):
    pass


def _validate_inputs(times, events, preds, strata=None):
    n = len(times)
    if not (len(events) == n and len(preds) == n):
        raise MetricInputError("times, events, and preds must have equal length")
    if strata is not None and len(strata) != n:
        raise MetricInputError("strata must have the same length as times")
    # events must be 0/1
    for e in events:
        if e not in (0, 1, True, False):
            raise MetricInputError("events must be binary (0/1)")
    # strata labels validation (when provided)
    if strata is not None:
        labels = set(strata)
        # allow subset but require known study types if both expected; here just ensure non-empty
        if len(labels) == 0:
            raise MetricInputError("strata must not be empty")


def harrell_c_index(times, events, preds):
    _validate_inputs(times, events, preds)
    n = len(times)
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
    _validate_inputs(times, events, preds, strata)
    labels = set(strata)
    # Official formula requires both study types. If only one domain present,
    # return that domain's C but clearly it is NOT the full competition score.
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

    if len(groups) == 2:
        # Official: 0.5*C1 + 0.5*C2
        return 0.5 * cs[0] + 0.5 * cs[1]
    # Single domain: return that domain's C (labelled type-2-only in callers)
    return cs[0] if len(cs) == 1 else sum(cs) / len(cs)