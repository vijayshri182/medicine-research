from novartis_bc.features.aggregation import ecg_features


def test_ecg_missing_all():
    # STUDYTYPE 1-like: QRS/PR all missing
    rows = [
        {"USUBJID": "p1", "ECGDAY": "10", "QTCFTIME": "420", "QTINTERV": "400", "QRSINTERV": "", "PRINTERV": "", "RRINTERV": "800", "EGHEARTRAT": "75"},
    ]
    agg = ecg_features(rows, cutoff_day=99.0)
    assert "p1" in agg
    assert agg["p1"].get("QRSINTERV_missing_count", 0) == 1
    assert agg["p1"].get("PRINTERV_missing_count", 0) == 1


def test_feature_availability_indicator():
    # ensure missing counts present even when some present
    rows = [
        {"USUBJID": "p1", "ECGDAY": "10", "QTCFTIME": "420", "QTINTERV": "400", "QRSINTERV": "90", "PRINTERV": "160", "RRINTERV": "800", "EGHEARTRAT": "75"},
    ]
    agg = ecg_features(rows, cutoff_day=99.0)
    assert agg["p1"].get("QRSINTERV_missing_count", 0) == 0