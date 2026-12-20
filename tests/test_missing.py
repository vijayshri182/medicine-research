from novartis_bc.data.missing import missing_counts, all_zero_columns, missingness_summary


def test_missing_counts():
    rows = [{"a": "1", "b": ""}, {"a": "", "b": "2"}]
    mc = missing_counts(rows)
    assert mc["a"] == 1
    assert mc["b"] == 1


def test_all_zero_columns():
    rows = [{"a": "0", "b": "1"}, {"a": "0", "b": "0"}]
    az = all_zero_columns(rows)
    assert "a" in az
    assert "b" not in az


def test_missingness_summary():
    rows = [{"a": "1", "b": ""}]
    s = missingness_summary(rows)
    assert s["n_rows"] == 1
    assert s["columns_with_missing"] == 1