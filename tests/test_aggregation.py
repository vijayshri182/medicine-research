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


def test_ecg_features():
    from novartis_bc.features.aggregation import ecg_features
    rows = [
        {"USUBJID": "p1", "ECGDAY": "10", "QTCFTIME": "450", "QRSINTERV": "7"},  # QRS out of range
        {"USUBJID": "p1", "ECGDAY": "20", "QTCFTIME": "", "QRSINTERV": "90"},
    ]
    agg = ecg_features(rows, cutoff_day=99.0)
    assert "p1" in agg
    assert agg["p1"]["ecg_n_obs"] == 2
    assert agg["p1"].get("QRSINTERV_oor_count", 0) >= 1


def test_day99_inclusion_exclusion():
    from novartis_bc.features.aggregation import aggregate_numeric_by_patient
    rows = [
        {"USUBJID": "p1", "VSTESTDAY": "99", "HRTRATE": "80"},
        {"USUBJID": "p1", "VSTESTDAY": "100", "HRTRATE": "90"},
    ]
    agg = aggregate_numeric_by_patient(rows, day_col="VSTESTDAY", value_cols=["HRTRATE"], cutoff_day=99.0)
    assert agg["p1"]["HRTRATE_count"] == 1
    assert agg["p1"]["HRTRATE_mean"] == 80.0


def test_missing_observation_date():
    from novartis_bc.features.aggregation import aggregate_numeric_by_patient
    rows = [
        {"USUBJID": "p1", "VSTESTDAY": "", "HRTRATE": "80"},
        {"USUBJID": "p1", "VSTESTDAY": "10", "HRTRATE": ""},
    ]
    agg = aggregate_numeric_by_patient(rows, day_col="VSTESTDAY", value_cols=["HRTRATE"], cutoff_day=99.0)
    assert agg == {} or agg.get("p1", {}).get("HRTRATE_count", 0) == 0


def test_patient_without_records():
    from novartis_bc.features.aggregation import aggregate_numeric_by_patient
    agg = aggregate_numeric_by_patient([], day_col="VSTESTDAY", value_cols=["HRTRATE"], cutoff_day=99.0)
    assert agg == {}


def test_multiple_records_same_day():
    from novartis_bc.features.aggregation import aggregate_numeric_by_patient
    rows = [
        {"USUBJID": "p1", "VSTESTDAY": "10", "HRTRATE": "80"},
        {"USUBJID": "p1", "VSTESTDAY": "10", "HRTRATE": "82"},
    ]
    agg = aggregate_numeric_by_patient(rows, day_col="VSTESTDAY", value_cols=["HRTRATE"], cutoff_day=99.0)
    assert agg["p1"]["HRTRATE_count"] == 2
    assert agg["p1"]["HRTRATE_mean"] == 81.0