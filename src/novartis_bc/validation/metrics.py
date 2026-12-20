"""Survival metrics: Harrell's C-index (concordance)."""
from __future__ import annotations

from typing import Iterable, List, Optional, Sequence


def harrell_c_index(
    times: Sequence[float],
    events: Sequence[int],
    preds: Sequence[float],
) -> float:
    """Harrell's C-index for right-censored survival data.

    Higher preds => higher risk (shorter survival). Returns 0.5 if no comparable pairs.
    Tie handling: equal risk scores receive 0.5 credit; equal event times (both
    events) receive 0.5 credit.
    """
    n = len(times)
    if not (len(events) == n and len(preds) == n):
        raise ValueError("times, events, preds must have equal length")
    conc = 0.0
    ties = 0.0
    permissible = 0.0
    for i in range(n):
        for j in range(i + 1, n):
            # both events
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
                else:  # equal times, both events
                    permissible += 1
                    ties += 1
            elif events[i] and not events[j]:
                if times[i] < times[j]:
                    permissible += 1
                    if preds[i] > preds[j]:
                        conc += 1
                    elif preds[i] == preds[j]:
                        ties += 1
            elif events[j] and not events[i]:
                if times[j] < times[i]:
                    permissible += 1
                    if preds[j] > preds[i]:
                        conc += 1
                    elif preds[j] == preds[i]:
                        ties += 1
    if permissible == 0:
        return 0.5
    return (conc + 0.5 * ties) / permissible


def domain_stratified_c_index(
    times: Sequence[float],
    events: Sequence[int],
    preds: Sequence[float],
    strata: Sequence,
    *,
    weights: str = "pairs",
) -> float:
    """Average Harrell's C across strata.

    weights='pairs': weight each stratum by its number of comparable pairs.
    weights='stratum': simple unweighted mean of stratum C-indices.
    """
    from collections import defaultdict

    groups = defaultdict(list)
    for t, e, p, s in zip(times, events, preds, strata):
        groups[s].append((t, e, p))
    if weights == "stratum":
        cs = []
        for g in groups.values():
            ts, es, ps = zip(*g)
            cs.append(harrell_c_index(ts, es, ps))
        return sum(cs) / len(cs) if cs else 0.5
    # pairs weighting
    total_pairs = 0.0
    weighted = 0.0
    for g in groups.values():
        ts, es, ps = zip(*g)
        # recompute permissible pairs for weight
        # use harrell with tracking: approximate weight by stratum permissible count
        # compute permissible count
        perm = 0.0
        n = len(ts)
        for i in range(n):
            for j in range(i + 1, n):
                ei, ej = es[i], es[j]
                ti, tj = ts[i], ts[j]
                if ei and ej:
                    perm += 1
                elif ei and not ej and ti < tj:
                    perm += 1
                elif ej and not ei and tj < ti:
                    perm += 1
        c = harrell_c_index(ts, es, ps)
        weighted += c * perm
        total_pairs += perm
    if total_pairs == 0:
        return 0.5
    return weighted / total_pairs