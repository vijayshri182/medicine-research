from novartis_bc.validation.metrics import harrell_c_index, domain_stratified_c_index, MetricInputError


def test_c_index_perfect():
    times = [1, 2, 3, 4]
    events = [1, 1, 1, 1]
    preds = [4, 3, 2, 1]
    assert harrell_c_index(times, events, preds) == 1.0


def test_c_index_worst():
    times = [1, 2, 3, 4]
    events = [1, 1, 1, 1]
    preds = [1, 2, 3, 4]
    assert harrell_c_index(times, events, preds) == 0.0


def test_c_index_censored():
    times = [1, 5, 5, 10]
    events = [1, 0, 1, 0]
    preds = [3, 2, 2.5, 1]
    c = harrell_c_index(times, events, preds)
    assert 0.0 <= c <= 1.0


def test_c_index_prediction_ties():
    times = [1, 2, 3]
    events = [1, 1, 1]
    preds = [2, 2, 1]
    c = harrell_c_index(times, events, preds)
    assert 0.5 <= c <= 1.0


def test_c_index_event_time_ties():
    times = [5, 5, 10]
    events = [1, 1, 0]
    preds = [3, 2, 1]
    c = harrell_c_index(times, events, preds)
    assert 0.0 <= c <= 1.0


def test_c_index_no_comparable_pairs():
    times = [1, 2, 3]
    events = [0, 0, 0]
    assert harrell_c_index(times, events, [1, 2, 3]) == 0.5


def test_domain_stratified_equal_weighting():
    times = [1, 2, 3, 4, 1, 2, 3, 4]
    events = [1, 1, 1, 1, 1, 1, 1, 1]
    preds = [4, 3, 2, 1, 1, 2, 3, 4]
    strata = [1, 1, 1, 1, 2, 2, 2, 2]
    c = domain_stratified_c_index(times, events, preds, strata)
    assert c == 0.5


def test_domain_stratified_perfect():
    times = [1, 2, 3, 4]
    events = [1, 1, 1, 1]
    preds = [4, 3, 2, 1]
    strata = [1, 1, 2, 2]
    c = domain_stratified_c_index(times, events, preds, strata)
    assert c == 1.0


def test_metric_unequal_lengths():
    try:
        harrell_c_index([1, 2], [1, 1], [1, 2, 3])
        assert False
    except MetricInputError:
        pass
    try:
        domain_stratified_c_index([1, 2], [1, 1], [1, 2], [1])
        assert False
    except MetricInputError:
        pass


def test_metric_missing_domain_single():
    times = [1, 2, 3, 4]
    events = [1, 1, 1, 1]
    preds = [4, 3, 2, 1]
    strata = [2, 2, 2, 2]
    try:
        domain_stratified_c_index(times, events, preds, strata)
        assert False
    except MetricInputError:
        pass
    # type-2-only explicitly
    from novartis_bc.validation.metrics import type2_only_c_index
    assert type2_only_c_index(times, events, preds) == 1.0


def test_metric_no_comparable_pairs_domain():
    times = [1, 2, 3, 4]
    events = [0, 0, 0, 0]
    strata = [1, 1, 2, 2]
    c = domain_stratified_c_index(times, events, preds=[1, 2, 3, 4], strata=strata)
    assert c == 0.5


def test_metric_unequal_domain_sizes():
    times = [1, 2, 3, 4, 5]
    events = [1, 1, 1, 1, 1]
    preds = [5, 4, 3, 2, 1]
    strata = [1, 1, 1, 2, 2]
    c = domain_stratified_c_index(times, events, preds, strata)
    assert c == 1.0


def test_metric_unexpected_label():
    try:
        domain_stratified_c_index([1, 2], [1, 1], [1, 2], [1, 3])
        assert False
    except MetricInputError:
        pass