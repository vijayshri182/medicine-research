"""Static and behavioral checks for the Phase 19 frozen Cox-only runner and packaging."""
import inspect
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pandas as pd
import pytest

import novartis_bc.pipeline as pipeline_module
from novartis_bc.kaggle_workflow import NotebookConfig, package_notebook
from novartis_bc.pipeline import run_frozen_candidate

ROOT = Path(__file__).resolve().parents[1]


def test_run_frozen_candidate_is_cox_only_with_frozen_config():
    src = inspect.getsource(run_frozen_candidate)

    assert "data_root=str(data_root), out_dir=str(out_dir), n_splits=5, seed=42," in src
    assert 'mode="final", prune_uncertain_categories=True,' in src
    assert "build_feature_frames(cfg)" in src
    assert 'assert_no_excluded_features(bundle["feature_cols"], False)' in src
    assert "PRUNED_CATEGORY_PREFIXES" in src

    assert "run_cox_cv(bundle, cfg)" in src
    assert "CoxPHFitter(penalizer=2.0, l1_ratio=0.0)" in src
    assert "predict_partial_hazard(Xte).values.ravel()" in src
    assert "run_gb_cv(" not in src
    assert "run_local_experiment(" not in src
    assert "HistGradientBoosting" not in src


def test_run_frozen_candidate_asserts_exact_frozen_feature_list():
    src = inspect.getsource(run_frozen_candidate)
    assert 'isinstance(frozen_feature_names, (list, tuple))' in src
    assert "len(frozen_names) == 140" in src
    assert "len(set(frozen_names)) == 140" in src
    assert "isinstance(name, str) for name in frozen_names" in src
    assert 'set(bundle["feature_cols"]) == set(frozen_names)' in src
    assert 'bundle["feature_cols"] = frozen_names' in src
    assert 'list(bundle["feature_cols"]) == list(frozen_feature_names)' in src
    assert "frozen_feature_match = False" not in src
    assert "frozen_feature_match = True" in src


def test_run_frozen_candidate_writes_and_validates_submission_csv():
    src = inspect.getsource(run_frozen_candidate)
    assert 'output_dir / "submission.csv"' in src
    assert "sub.to_csv(sub_path, index=False)" in src
    assert "validate_submission(" in src
    assert 'bundle["test"]["USUBJID"].astype(str).tolist()' in src


def test_run_frozen_candidate_record_shape_is_safe():
    src = inspect.getsource(run_frozen_candidate)
    required_keys = [
        "model", "feature_variant", "n_features", "penalizer", "l1_ratio",
        "n_splits", "seed", "cv_mean", "cv_std", "fold_scores",
        "risk_direction", "submission_path", "submission_validation",
        "frozen_feature_match", "type2_only", "type1_validated",
        "leaderboard_submitted",
    ]
    for key in required_keys:
        assert f'"{key}":' in src, key
    assert '"model": "cox_ph"' in src
    assert '"penalizer": 2.0' in src
    assert '"l1_ratio": 0.0' in src
    assert '"risk_direction": "higher_prediction_higher_risk"' in src
    assert '"type2_only": True' in src
    assert '"type1_validated": False' in src
    assert '"leaderboard_submitted": False' in src
    assert '"oof":' not in src
    assert '"test_pred":' not in src


def _final_notebook_source():
    nb = json.loads((ROOT / "notebooks" / "kaggle_final.ipynb").read_text(encoding="utf-8"))
    return "\n".join("".join(c.get("source", [])) for c in nb["cells"] if c.get("cell_type") == "code")


def test_final_notebook_uses_frozen_runner_only():
    src = _final_notebook_source()
    assert "import json, os" in src
    assert "phase18_frozen_features.json" in src
    assert "raise FileNotFoundError" in src
    assert "['feature_names']" in src
    assert "from novartis_bc.pipeline import run_frozen_candidate" in src
    assert "run_frozen_candidate(DATA_ROOT, '.', frozen_feature_names=names)" in src
    assert "phase19_run_record.json" in src
    assert "print('fold_scores=', record['fold_scores'])" in src
    assert "run_local_experiment(" not in src
    assert "HistGradientBoosting" not in src
    assert "competitions submit" not in src.lower()


def _make_package_root(root: Path, frozen_data):
    nb = root / "notebooks"
    nb.mkdir(parents=True, exist_ok=True)
    (nb / "kaggle_baseline.ipynb").write_text(
        '{"cells":[],"metadata":{},"nbformat":4,"nbformat_minor":5}', encoding="utf-8"
    )
    src_pkg = root / "src" / "novartis_bc"
    src_pkg.mkdir(parents=True, exist_ok=True)
    (src_pkg / "__init__.py").write_text("", encoding="utf-8")
    if frozen_data is not None:
        frozen = root / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"
        frozen.parent.mkdir(parents=True, exist_ok=True)
        frozen.write_text(json.dumps(frozen_data), encoding="utf-8")


def test_package_notebook_copies_frozen_feature_metadata():
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        expected = {"n_features": 140, "feature_names": [f"F{i:03d}" for i in range(140)]}
        _make_package_root(root, expected)

        cfg = NotebookConfig(
            name="baseline", notebook_path="notebooks/kaggle_baseline.ipynb",
            kernel_slug="novartis-bc-baseline", title="T",
        )
        out_dir = root / "artifacts" / "kaggle" / "baseline"
        result = package_notebook(cfg, "user1", project_root=root, output_dir=out_dir)

        assert result["success"] is True
        copied = out_dir / "phase18_frozen_features.json"
        assert result["frozen_features_path"] == str(copied)
        assert json.loads(copied.read_text(encoding="utf-8")) == expected


def test_package_notebook_fails_when_frozen_json_missing():
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        _make_package_root(root, None)
        cfg = NotebookConfig(
            name="baseline", notebook_path="notebooks/kaggle_baseline.ipynb",
            kernel_slug="novartis-bc-baseline", title="T",
        )
        result = package_notebook(cfg, "user1", project_root=root, output_dir=root / "out")
        assert result["success"] is False
        assert "Frozen feature JSON missing" in result["error"]


def test_package_notebook_fails_when_frozen_json_has_139_features():
    import tempfile

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        _make_package_root(root, {"n_features": 139, "feature_names": [f"F{i:03d}" for i in range(139)]})
        cfg = NotebookConfig(
            name="baseline", notebook_path="notebooks/kaggle_baseline.ipynb",
            kernel_slug="novartis-bc-baseline", title="T",
        )
        result = package_notebook(cfg, "user1", project_root=root, output_dir=root / "out")
        assert result["success"] is False
        assert "n_features==140" in result["error"]


def _synthetic_bundle(feature_names, test_ids):
    n_train = 3
    n_test = len(test_ids)
    return {
        "feature_cols": list(feature_names),
        "test": pd.DataFrame({"USUBJID": list(test_ids)}),
        "X_raw": pd.DataFrame({name: [float(i + 1)] * n_train for i, name in enumerate(feature_names)}),
        "X_test_raw": pd.DataFrame({name: [0.5] * n_test for i, name in enumerate(feature_names)}),
        "cat_cols": [],
        "y_time": np.array([10.0, 20.0, 30.0]),
        "y_event": np.array([1, 0, 1]),
        "groups": np.array(["A", "B", "C"]),
    }


@pytest.mark.parametrize(
    "bad_names",
    [
        None,
        [f"F{i:03d}" for i in range(139)],  # wrong length
        [f"F{i:03d}" for i in range(139)] + ["WRONG"],  # wrong member
        [f"F{i:03d}" for i in range(139)] + [123],  # non-string
    ],
)
def test_run_frozen_candidate_rejects_bad_frozen_list_before_fitting(tmp_path, monkeypatch, bad_names):
    names = [f"F{i:03d}" for i in range(140)]
    bundle = _synthetic_bundle(names, ["T1"])
    monkeypatch.setattr(pipeline_module, "build_feature_frames", lambda cfg: bundle)
    run_cox_mock = Mock(side_effect=AssertionError("run_cox_cv must not be called"))
    monkeypatch.setattr(pipeline_module, "run_cox_cv", run_cox_mock)

    with pytest.raises(AssertionError):
        run_frozen_candidate("data", tmp_path, bad_names)
    assert run_cox_mock.call_count == 0


def test_run_frozen_candidate_writes_valid_submission_with_dynamic_ids(tmp_path, monkeypatch):
    names = [f"F{i:03d}" for i in range(140)]
    test_ids = ["T1", "T2", "T3"]
    bundle = _synthetic_bundle(names, test_ids)
    captured_cfg = {}

    def fake_build(cfg):
        captured_cfg["cfg"] = cfg
        return bundle

    monkeypatch.setattr(pipeline_module, "build_feature_frames", fake_build)
    monkeypatch.setattr(
        pipeline_module, "run_cox_cv",
        lambda b, c: {"cv_mean": 0.5, "cv_std": 0.01, "fold_scores": [0.5, 0.5]},
    )
    monkeypatch.setattr(
        pipeline_module, "prepare_full",
        lambda X_raw, X_test_raw, cat_cols: (
            pd.DataFrame({"F000": [1.0, 2.0, 3.0]}),
            pd.DataFrame({"F000": [0.5, 0.6, 0.7]}),
        ),
    )

    cox_inits = []

    class FakeCox:
        def __init__(self, penalizer=None, l1_ratio=None):
            cox_inits.append((penalizer, l1_ratio))

        def fit(self, *args, **kwargs):
            return self

        def predict_partial_hazard(self, X):
            return SimpleNamespace(values=np.array([[1.2], [0.8], [1.0]]))

    monkeypatch.setattr("lifelines.CoxPHFitter", FakeCox)

    record = run_frozen_candidate("data", tmp_path, names)

    cfg = captured_cfg["cfg"]
    assert cfg.mode == "final"
    assert cfg.prune_uncertain_categories is True
    assert cfg.n_splits == 5
    assert cfg.seed == 42
    assert cox_inits == [(2.0, 0.0)]
    assert record["model"] == "cox_ph"
    assert record["n_features"] == 140
    assert record["frozen_feature_match"] is True
    assert record["risk_direction"] == "higher_prediction_higher_risk"
    assert record["submission_validation"] == {"n_rows": 3, "finite": True, "ids_match": True}
    assert "T1" not in json.dumps(record)

    sub = pd.read_csv(tmp_path / "submission.csv", dtype={"USUBJID": str})
    assert list(sub.columns) == ["USUBJID", "prediction"]
    assert sub["USUBJID"].tolist() == test_ids
    assert np.isfinite(sub["prediction"].to_numpy()).all()
