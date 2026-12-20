import os
import pytest
from novartis_bc.data.loader import (
    load_baseline, load_longitudinal, discover_longitudinal_tables,
    discover_data_root,
)


def test_discover_data_root(data_root):
    assert os.path.isdir(data_root)
    assert os.path.exists(os.path.join(data_root, "train.csv"))


def test_load_baseline_train(data_root):
    rows = load_baseline(data_root, "train")
    assert len(rows) == 1146
    assert "USUBJID" in rows[0]
    assert "PROGRESS" in rows[0]


def test_load_baseline_test(data_root):
    rows = load_baseline(data_root, "test")
    assert len(rows) == 6
    assert "PROGRESS" not in rows[0]


def test_load_longitudinal(data_root):
    rows = load_longitudinal(data_root, "train", "VS")
    assert len(rows) > 0
    assert "USUBJID" in rows[0]
    assert "VSTESTDAY" in rows[0]


def test_discover_tables(data_root):
    tabs = discover_longitudinal_tables(data_root, "train")
    assert set(tabs) == {"ECG", "ECOG", "PriorMED", "PriorRAD", "PriorSUR", "QS1", "QS2", "VS"}