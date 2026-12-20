from novartis_bc.features.aggregation import aggregate_numeric_by_patient


def test_aggregation_cutoff():
    rows = [
        {"USUBJID": "p1", "VSTESTDAY": "10", "HRTRATE": "80"},
        {"USUBJID": "p1", "VSTESTDAY": "120", "HRTRATE": "90"},  # beyond cutoff
        {"USUBJID": "p2", "VSTESTDAY": "50", "HRTRATE": "70"},
    ]
    agg = aggregate_numeric_by_patient(rows, day_col="VSTESTDAY", value_cols=["HRTRATE"], cutoff_day=99.0)
    assert "p1" in agg
    assert agg["p1"]["HRTRATE_count"] == 1
    assert agg["p1"]["HRTRATE_mean"] == 80.0
    assert "p2" in agg


def test_aggregation_empty():
    agg = aggregate_numeric_by_patient([], day_col="VSTESTDAY", value_cols=["HRTRATE"])
    assert agg == {}