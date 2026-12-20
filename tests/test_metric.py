from novartis_bc.validation.metrics import harrell_c_index, domain_stratified_c_index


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
    # stratum 0: perfect (C=1), stratum 1: worst (C=0) -> average 0.5
    times = [1, 2, 3, 4, 1, 2, 3, 4]
    events = [1, 1, 1, 1, 1, 1, 1, 1]
    preds = [4, 3, 2, 1, 1, 2, 3, 4]
    strata = [0, 0, 0, 0, 1, 1, 1, 1]
    c = domain_stratified_c_index(times, events, preds, strata)
    assert c == 0.5


def test_domain_stratified_perfect():
    times = [1, 2, 3, 4]
    events = [1, 1, 1, 1]
    preds = [4, 3, 2, 1]
    strata = [0, 0, 1, 1]
    c = domain_stratified_c_index(times, events, preds, strata)
    assert c == 1.0