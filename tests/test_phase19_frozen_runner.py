"""Phase 19.1: self-contained frozen notebook packaging + runner safety tests."""
import base64, hashlib, io, json, os, subprocess, sys, zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import novartis_bc.pipeline as pipeline_module
from novartis_bc.kaggle_workflow import (
    NotebookConfig,
    build_embedded_source_archive,
    load_frozen_feature_config,
    package_notebook,
    render_self_contained_final_notebook,
    sha256_bytes,
)
from novartis_bc.pipeline import run_frozen_candidate

FROZEN_JSON = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"


def _final_notebook_source(nb=None):
    if nb is None:
        nb = json.loads((ROOT / "notebooks" / "kaggle_final.ipynb").read_text(encoding="utf-8"))
    return "\n".join("".join(c.get("source", [])) for c in nb["cells"] if c.get("cell_type") == "code")


def test_authoritative_frozen_json_is_140_unique():
    data = json.loads(FROZEN_JSON.read_text(encoding="utf-8"))
    names = data["feature_names"]
    assert data["n_features"] == 140
    assert len(names) == 140
    assert len(set(names)) == 140
    assert all(isinstance(n, str) and n for n in names)


def test_notebook_contains_embedded_frozen_config_and_matching_hash():
    nb = json.loads((ROOT / "notebooks" / "kaggle_final.ipynb").read_text(encoding="utf-8"))
    src = _final_notebook_source(nb)
    assert "EMBEDDED_FROZEN_JSON_B64" in src
    assert "EMBEDDED_SRC_ZIP_B64" in src
    assert "EXPECTED_FROZEN_SHA256" in src
    start = src.index("EMBEDDED_FROZEN_JSON_B64 = (\n") + len("EMBEDDED_FROZEN_JSON_B64 = (\n")
    end = src.index(")\nEMBEDDED_SRC_ZIP_B64")
    frozen_b64 = "".join(eval(line) for line in src[start:end].strip().splitlines())
    frozen_bytes = base64.b64decode(frozen_b64.encode("ascii"))
    authoritative = FROZEN_JSON.read_bytes()
    assert hashlib.sha256(frozen_bytes).hexdigest() == hashlib.sha256(authoritative).hexdigest()
    payload = json.loads(frozen_bytes.decode("utf-8"))
    assert payload["n_features"] == 140
    assert len(payload["feature_names"]) == 140
    assert len(set(payload["feature_names"])) == 140


def test_embedded_source_archive_extracts_and_imports_cleanly(tmp_path):
    archive = build_embedded_source_archive(ROOT)
    extract_dir = tmp_path / "src"
    extract_dir.mkdir()
    with zipfile.ZipFile(io.BytesIO(archive)) as zf:
        zf.extractall(extract_dir)
    assert (extract_dir / "novartis_bc" / "pipeline.py").exists()
    assert (extract_dir / "novartis_bc" / "submission" / "validator.py").exists()
    code = (
        "import sys, json; "
        f"sys.path.insert(0, {str(extract_dir)!r}); "
        "from novartis_bc.pipeline import run_frozen_candidate; "
        "from novartis_bc.submission.validator import validate_submission; "
        "print(json.dumps({'ok':True}))"
    )
    env = dict(os.environ)
    env.pop("PYTHONPATH", None)
    r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, cwd=str(tmp_path))
    assert r.returncode == 0, r.stdout + "\n" + r.stderr
    assert json.loads(r.stdout.strip().splitlines()[-1])["ok"] is True


def test_no_dependency_on_preexisting_working_frozen_json(tmp_path):
    rendered = render_self_contained_final_notebook(ROOT)
    src = _final_notebook_source(rendered["notebook"])
    assert "EMBEDDED_FROZEN_JSON_B64" in src
    assert "base64.b64decode(EMBEDDED_FROZEN_JSON_B64.encode('ascii'))" in src
    assert "frozen_path.write_bytes(frozen_bytes)" in src
    start = src.index("EMBEDDED_FROZEN_JSON_B64 = (\n") + len("EMBEDDED_FROZEN_JSON_B64 = (\n")
    end = src.index(")\nEMBEDDED_SRC_ZIP_B64")
    frozen_b64 = "".join(eval(line) for line in src[start:end].strip().splitlines())
    frozen_bytes = base64.b64decode(frozen_b64.encode("ascii"))
    out = tmp_path / "phase18_frozen_features.json"
    assert not out.exists()
    out.write_bytes(frozen_bytes)
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["n_features"] == 140 and len(data["feature_names"]) == 140


def test_notebook_invokes_only_frozen_runner_and_has_no_hgb_path():
    src = _final_notebook_source()
    assert "from novartis_bc.pipeline import run_frozen_candidate" in src
    assert "run_frozen_candidate(DATA_ROOT, str(work), frozen_feature_names=names)" in src
    for bad in ["run_local_experiment(", "run_gb_cv(", "HistGradientBoosting", "competitions submit", "c submit"]:
        assert bad.lower() not in src.lower()


def test_notebook_has_required_runtime_diagnostics():
    src = _final_notebook_source()
    for token in [
        "phase19_diagnostics.json",
        "embedded_frozen_json_sha256",
        "frozen_feature_count",
        "extracted_src_dir",
        "required_imports",
        "model_config",
        "input_files_sample",
        "python_version",
        "lifelines_version",
        "EXPECTED_LIFELINES_VERSION",
        "dependency_install",
        "DATA_ROOT",
    ]:
        assert token in src, token


def test_lifelines_version_pinned_to_local_validated_version():
    from novartis_bc.kaggle_workflow import LIFELINES_VERSION
    import lifelines
    assert LIFELINES_VERSION == "0.30.3"
    assert lifelines.__version__ == LIFELINES_VERSION


def test_final_package_includes_offline_lifelines_dataset_and_install_logic(tmp_path):
    cfg = NotebookConfig(name="final", notebook_path="notebooks/kaggle_final.ipynb", kernel_slug="novartis-bc-final", title="T")
    result = package_notebook(cfg, "user1", project_root=ROOT, output_dir=tmp_path)
    assert result["success"] is True
    assert "indiancouple/novartis-bc-lifelines-deps" in result["dataset_sources"]
    meta = json.loads((tmp_path / "kernel-metadata.json").read_text(encoding="utf-8"))
    assert "indiancouple/novartis-bc-lifelines-deps" in meta["dataset_sources"]
    assert meta["enable_internet"] is False
    src = _final_notebook_source(json.loads((tmp_path / "notebook.ipynb").read_text(encoding="utf-8")))
    assert "lifelines*.whl" in src
    assert "--no-index" in src
    assert "find-links" in src
    assert "lifelines=={EXPECTED_LIFELINES_VERSION}" in src or "EXPECTED_LIFELINES_VERSION" in src


def test_packaged_final_notebook_is_self_contained_and_hash_matches(tmp_path):
    cfg = NotebookConfig(name="final", notebook_path="notebooks/kaggle_final.ipynb", kernel_slug="novartis-bc-final", title="T")
    result = package_notebook(cfg, "user1", project_root=ROOT, output_dir=tmp_path)
    assert result["success"] is True
    assert result["self_contained"] is True
    packaged = json.loads((tmp_path / "notebook.ipynb").read_text(encoding="utf-8"))
    src = _final_notebook_source(packaged)
    assert "EMBEDDED_FROZEN_JSON_B64" in src
    assert "EMBEDDED_SRC_ZIP_B64" in src
    assert result["frozen_features_sha256"] == sha256_bytes(FROZEN_JSON.read_bytes())
    assert f"EXPECTED_FROZEN_SHA256 = {result['frozen_features_sha256']!r}" in src


def test_run_frozen_candidate_is_cox_only_with_frozen_config():
    src = inspect_source(run_frozen_candidate)
    assert "data_root=str(data_root), out_dir=str(out_dir), n_splits=5, seed=42," in src
    assert 'mode="final", prune_uncertain_categories=True,' in src
    assert "build_feature_frames(cfg)" in src
    assert 'assert_no_excluded_features(bundle["feature_cols"], False)' in src
    assert "run_cox_cv(bundle, cfg)" in src
    assert "CoxPHFitter(penalizer=2.0, l1_ratio=0.0)" in src
    assert "predict_partial_hazard(Xte).values.ravel()" in src
    for bad in ["run_gb_cv(", "run_local_experiment(", "HistGradientBoosting"]:
        assert bad not in src


def inspect_source(obj):
    import inspect
    return inspect.getsource(obj)


def test_run_frozen_candidate_asserts_exact_frozen_feature_set_and_order():
    src = inspect_source(run_frozen_candidate)
    assert "len(frozen_names) == 140" in src
    assert "len(set(frozen_names)) == 140" in src
    assert 'set(bundle["feature_cols"]) == set(frozen_names)' in src
    assert 'bundle["feature_cols"] = frozen_names' in src
    assert 'list(bundle["feature_cols"]) == list(frozen_feature_names)' in src


def test_run_frozen_candidate_record_shape_safe():
    src = inspect_source(run_frozen_candidate)
    for key in ["model", "feature_variant", "n_features", "penalizer", "l1_ratio", "n_splits", "seed", "cv_mean", "cv_std", "fold_scores", "risk_direction", "submission_path", "submission_validation", "frozen_feature_match", "type2_only", "type1_validated", "leaderboard_submitted"]:
        assert f'"{key}":' in src
    assert '"oof":' not in src
    assert '"test_pred":' not in src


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


@pytest.mark.parametrize("bad_names", [None, [f"F{i:03d}" for i in range(139)], [f"F{i:03d}" for i in range(139)] + ["WRONG"], [f"F{i:03d}" for i in range(139)] + [123]])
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
    monkeypatch.setattr(pipeline_module, "build_feature_frames", lambda cfg: bundle)
    monkeypatch.setattr(pipeline_module, "run_cox_cv", lambda b, c: {"cv_mean": 0.5, "cv_std": 0.01, "fold_scores": [0.5, 0.5]})
    monkeypatch.setattr(pipeline_module, "prepare_full", lambda X_raw, X_test_raw, cat_cols: (pd.DataFrame({"F000": [1.0, 2.0, 3.0]}), pd.DataFrame({"F000": [0.5, 0.6, 0.7]})))
    class FakeCox:
        def __init__(self, penalizer=None, l1_ratio=None): self.args=(penalizer,l1_ratio)
        def fit(self, *args, **kwargs): return self
        def predict_partial_hazard(self, X): return SimpleNamespace(values=np.array([[1.2],[0.8],[1.0]]))
    monkeypatch.setattr("lifelines.CoxPHFitter", FakeCox)
    record = run_frozen_candidate("data", tmp_path, names)
    assert record["model"] == "cox_ph"
    assert record["n_features"] == 140
    assert record["frozen_feature_match"] is True
    assert record["risk_direction"] == "higher_prediction_higher_risk"
    assert record["submission_validation"] == {"n_rows": 3, "finite": True, "ids_match": True}
    sub = pd.read_csv(tmp_path / "submission.csv", dtype={"USUBJID": str})
    assert list(sub.columns) == ["USUBJID", "prediction"]
    assert sub["USUBJID"].tolist() == test_ids
    assert np.isfinite(sub["prediction"].to_numpy()).all()
