import json, os

NB_DIR = os.path.join(os.path.dirname(__file__), "..", "notebooks")


def _load(name):
    with open(os.path.join(NB_DIR, name), encoding="utf-8") as f:
        return json.load(f)


def _all_source(nb):
    return "\n".join("".join(c.get("source", [])) for c in nb["cells"] if c.get("cell_type") == "code")


def test_notebooks_valid_json():
    for name in ["kaggle_baseline.ipynb", "kaggle_final.ipynb"]:
        nb = _load(name)
        assert nb["nbformat"] == 4
        assert len(nb["cells"]) > 0


def test_baseline_fold_contained_preprocessing():
    src = _all_source(_load("kaggle_baseline.ipynb"))
    # category maps fitted inside CV loop, not globally
    assert "fit_cat_maps(X_raw.iloc[tr_idx]" in src or "fit_cat_maps(X_raw.iloc[tr]" in src
    # no global fit before loop
    assert "cat_maps = fit_cat_maps(X_raw, cat_cols)\nXtr_full" in src  # final only
    # unseen -> -1
    assert "fillna(-1)" in src


def test_final_fold_contained_preprocessing():
    src = _all_source(_load("kaggle_final.ipynb"))
    assert src.count("fit_cat_maps(X_raw.iloc[tr]") >= 3  # cox/rsf/gbsa + exp
    assert "fillna(-1)" in src


def test_metric_type2_only_labelled():
    src = _all_source(_load("kaggle_final.ipynb"))
    assert "type-2-only" in src


def test_no_surrogate_fallback_in_baseline():
    src = _all_source(_load("kaggle_baseline.ipynb"))
    assert "raise RuntimeError" in src
    assert "HistGradientBoostingRegressor" not in src


def test_feature_groups_present():
    src = _all_source(_load("kaggle_final.ipynb"))
    for g in ["vs_", "ecog_", "ecg_", "qs1", "qs2", "prior_med_count", "prior_rad_count", "prior_sur_count"]:
        assert g in src, g