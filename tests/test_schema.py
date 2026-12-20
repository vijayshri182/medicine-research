import pytest
from novartis_bc.data.loader import load_baseline, load_longitudinal
from novartis_bc.data.schema import (
    validate_baseline, validate_longitudinal, validate_train_test_alignment,
    check_referential_integrity,
)


def test_validate_baseline_train(data_root):
    rows = load_baseline(data_root, "train")
    validate_baseline(rows, "train")  # no exception


def test_validate_baseline_test(data_root):
    rows = load_baseline(data_root, "test")
    validate_baseline(rows, "test")


def test_validate_longitudinal_all(data_root):
    for t in ["VS", "ECOG", "ECG", "QS1", "QS2", "PriorMED", "PriorRAD", "PriorSUR"]:
        rows = load_longitudinal(data_root, "train", t)
        validate_longitudinal(t, rows)


def test_train_test_alignment(data_root):
    tr = load_baseline(data_root, "train")
    te = load_baseline(data_root, "test")
    validate_train_test_alignment(tr, te)


def test_referential_integrity(data_root):
    base = load_baseline(data_root, "train")
    long = load_longitudinal(data_root, "train", "VS")
    ri = check_referential_integrity(base, long, "VS")
    assert ri["long_not_in_baseline"] == 0