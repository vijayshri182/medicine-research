import pytest
from novartis_bc.validation.leakage import (
    assert_no_forbidden_features, assert_patient_level_split, assert_day99_cutoff,
)


def test_forbidden_features():
    with pytest.raises(ValueError):
        assert_no_forbidden_features(["age", "PROGRESS"])
    assert_no_forbidden_features(["age", "stage"])  # ok


def test_patient_overlap():
    with pytest.raises(ValueError):
        assert_patient_level_split(["a", "b"], ["b", "c"])
    assert_patient_level_split(["a"], ["b"])  # ok


def test_day99_cutoff():
    with pytest.raises(ValueError):
        assert_day99_cutoff([10, 50, 100])
    assert_day99_cutoff([10, 50, 99])  # ok