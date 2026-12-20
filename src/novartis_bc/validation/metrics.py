"""Survival metrics: Harrell's C-index (concordance)."""
from __future__ import annotations


class MetricInputError(ValueError):
    pass


OFFICIAL_STUDY_TYPES = {1, 2}


def _validate_inputs(times, events, preds, strata=None):
    n = len(times)
    if not (len(events) == n and len(preds) == n):
        raise MetricInputError("times, events, and preds must have equal length")
    if strata is not None and len(strata) != n:
        raise MetricInputError("strata must have the same length as times")
    for e in events:
        if e not in (0, 1, True, False):
            raise MetricInputError("events must be binary (0/1)")
    if strata is not None:
        labels = set(strata)
        if not labels.issubset(OFFICIAL_STUDY_TYPES):
            raise MetricInputError(
                "unexpected study-type labels: %s (expected subset of %s)"
                % (sorted(labels), sorted(OFFICIAL_STUDY_TYPES))
            )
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
    """Official competition score: 0.5*C(1)+0.5*C(2).

    Requires both study types 1 and 2 to be present. Raises otherwise so a
    single-domain result is never silently reported as the official score.
    """
    _validate_inputs(times, events, preds, strata)
    labels = set(strata)
    if labels != OFFICIAL_STUDY_TYPES:
        raise MetricInputError(
            "official domain-stratified score requires both study types 1 and 2; "
            "got %s. Use type2_only_c_index for single-domain validation."
            % sorted(labels)
        )
    from collections import OrderedDict

    groups = OrderedDict()
    for t, e, p, s in zip(times, events, preds, strata):
        groups.setdefault(s, []).append((t, e, p))

    cs = []
    for g in groups.values():
        ts = [x[0] for x in g]
        es = [x[1] for x in g]
        ps = [x[2] for x in g]
        cs.append(harrell_c_index(ts, es, ps))

    return 0.5 * cs[0] + 0.5 * cs[1]


def type2_only_c_index(times, events, preds):
    """Explicitly labelled type-2-only validation (NOT the official score)."""
    return harrell_c_index(times, events, preds)