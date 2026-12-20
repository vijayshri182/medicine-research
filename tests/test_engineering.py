from novartis_bc.features.engineering import build_patient_features


def test_build_features_train(data_root):
    rows = build_patient_features(data_root, "train")
    assert len(rows) == 1146
    # new aggregated columns present
    assert any(k.startswith("vs__") for k in rows[0])
    assert any(k.startswith("ecg__") for k in rows[0])
    assert any(k.startswith("prior_med__") for k in rows[0])
    # all rows have same keys
    keys = set(rows[0].keys())
    assert all(set(r.keys()) == keys for r in rows)


def test_build_features_test(data_root):
    rows = build_patient_features(data_root, "test")
    assert len(rows) == 6
    tr = build_patient_features(data_root, "train")
    keys_tr = set(tr[0].keys()) - {"PROGRESS", "PROGRESSDAY"}
    keys_te = set(rows[0].keys())
    assert keys_tr == keys_te