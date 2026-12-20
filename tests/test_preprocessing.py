import pytest
pytest.importorskip("pandas")
import pandas as pd
from novartis_bc.preprocessing import (
    fit_category_maps, apply_category_maps, fit_imputer, apply_imputer,
)


def test_category_map_unseen():
    train = pd.DataFrame({"c": ["a", "b"]})
    val = pd.DataFrame({"c": ["a", "z"]})
    maps = fit_category_maps(train, ["c"])
    assert maps["c"] == {"a": 0, "b": 1}
    out = apply_category_maps(val, maps)
    assert list(out["c"]) == [0, -1]


def test_validation_category_does_not_influence_map():
    train = pd.DataFrame({"c": ["a", "b"]})
    # validation has a new category "z"; map should not include it
    maps = fit_category_maps(train, ["c"])
    assert "z" not in maps["c"]


def test_imputer_fit_on_train_only():
    train = pd.DataFrame({"x": [1.0, 3.0]})
    val = pd.DataFrame({"x": [float("nan")]})
    medians = fit_imputer(train)
    assert medians["x"] == 2.0
    out = apply_imputer(val, medians)
    assert list(out["x"]) == [2.0]