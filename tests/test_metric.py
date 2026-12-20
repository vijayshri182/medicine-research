from novartis_bc.validation.metrics import harrell_c_index, domain_stratified_c_index


def test_c_index_perfect():
    times = [1, 2, 3, 4]
    events = [1, 1, 1, 1]
    preds = [4, 3, 2, 1]  # higher risk for shorter survival
    c = harrell_c_index(times, events, preds)
    assert c == 1.0


def test_c_index_random_around_half():
    times = [1, 2, 3, 4]
    events = [1, 1, 1, 1]
    preds = [1, 2, 3, 4]  # opposite -> 0
    c = harrell_c_index(times, events, preds)
    assert c == 0.0


def test_c_index_censored():
    times = [1, 5, 5, 10]
    events = [1, 0, 1, 0]
    preds = [3, 2, 2.5, 1]
    c = harrell_c_index(times, events, preds)
    assert 0.0 <= c <= 1.0


def test_domain_stratified():
    times = [1, 2, 3, 4]
    events = [1, 1, 1, 1]
    preds = [4, 3, 2, 1]
    strata = [1, 1, 2, 2]
    c = domain_stratified_c_index(times, events, preds, strata)
    assert c == 1.0