import pytest
from novartis_bc.validation.leakage import (
    assert_no_forbidden_features, assert_patient_level_split, assert_day99_cutoff,
    flag_unverified_features, assert_features_allowlist,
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


def test_flag_unverified():
    feats = ["age", "SAECOUNT", "STAGEBSL"]
    flagged = flag_unverified_features(feats)
    assert "SAECOUNT" in flagged
    assert "age" not in flagged


def test_allowlist():
    with pytest.raises(ValueError):
        assert_features_allowlist(["a", "b"], {"a"})
    assert_features_allowlist(["a"], {"a"})  # ok