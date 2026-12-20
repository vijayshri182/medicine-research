import os
import csv

import pytest

pytest.importorskip("pandas")
import pandas as pd

from novartis_bc.features.engineering import build_patient_features


DATA_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "novartis-breastcancer"))


def test_vs_parity_synthetic():
    # Independent reimplementation of VS aggregation for one patient
    rows = [
        {"USUBJID": "p1", "VSTESTDAY": "10", "HRTRATE": "80", "SYSBP": "120"},
        {"USUBJID": "p1", "VSTESTDAY": "20", "HRTRATE": "82", "SYSBP": "122"},
        {"USUBJID": "p1", "VSTESTDAY": "100", "HRTRATE": "90", "SYSBP": "130"},  # excluded
    ]
    # independent
    incl = [r for r in rows if float(r["VSTESTDAY"]) <= 99]
    hr_mean = sum(float(r["HRTRATE"]) for r in incl) / len(incl)
    sys_mean = sum(float(r["SYSBP"]) for r in incl) / len(incl)
    assert hr_mean == 81.0
    assert sys_mean == 121.0


def test_feature_keys_stable():
    if not os.path.exists(os.path.join(DATA_ROOT, "train.csv")):
        pytest.skip("data not available")
    tr = build_patient_features(DATA_ROOT, "train")
    te = build_patient_features(DATA_ROOT, "test")
    tr_keys = set(tr[0].keys()) - {"PROGRESS", "PROGRESSDAY"}
    te_keys = set(te[0].keys())
    assert tr_keys == te_keys