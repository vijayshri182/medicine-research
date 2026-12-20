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


def test_notebooks_use_shared_pipeline():
    for name in ["kaggle_baseline.ipynb", "kaggle_final.ipynb"]:
        src = _all_source(_load(name))
        # no duplicated feature engineering logic
        assert "def agg_numeric" not in src
        assert "def make_features" not in src
        assert "fit_cat_maps(" not in src
    baseline_src = _all_source(_load("kaggle_baseline.ipynb"))
    assert "from novartis_bc.pipeline import PipelineConfig, run_local_experiment" in baseline_src
    assert "run_local_experiment(cfg)" in baseline_src


def test_notebooks_do_not_submit():
    for name in ["kaggle_baseline.ipynb", "kaggle_final.ipynb"]:
        src = _all_source(_load(name)).lower()
        assert "competitions submit" not in src
        assert "kaggle competitions" not in src


def test_pipeline_has_fold_contained_preprocessing():
    # the real logic lives in shared pipeline
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "src" / "novartis_bc" / "pipeline.py"
    src = p.read_text(encoding="utf-8")
    assert "def prepare_fold" in src
    assert "fit_category_maps(Xtr" in src
    assert "fit_imputer(Xtr)" in src
    assert "apply_imputer(Xva" in src


def test_pipeline_no_leakage_columns():
    from pathlib import Path
    p = Path(__file__).resolve().parents[1] / "src" / "novartis_bc" / "pipeline.py"
    src = p.read_text(encoding="utf-8")
    assert "UNVERIFIED" in src
    assert "SAECOUNT" in src
