import json
import os
from pathlib import Path

import pytest

from novartis_bc.pipeline import PipelineConfig, build_feature_frames, run_local_experiment


DATA_ROOT = Path(__file__).resolve().parents[1] / "novartis-breastcancer"


def test_build_feature_frames_baseline():
    if not (DATA_ROOT / "train.csv").exists():
        pytest.skip("data not available")
    cfg = PipelineConfig(data_root=str(DATA_ROOT), mode="baseline")
    b = build_feature_frames(cfg)
    assert b["X_raw"].shape[0] == b["train"].shape[0]
    assert len(b["feature_cols"]) > 0
    assert "PROGRESS" not in b["X_raw"].columns
    assert "PROGRESSDAY" not in b["X_raw"].columns


def test_local_baseline_experiment_smoke(tmp_path):
    if not (DATA_ROOT / "train.csv").exists():
        pytest.skip("data not available")
    cfg = PipelineConfig(data_root=str(DATA_ROOT), out_dir=str(tmp_path), mode="baseline", n_splits=3, max_estimators=50)
    rec = run_local_experiment(cfg)
    assert rec["type2_only_c_index_cv_mean"] > 0
    assert len(rec["cv_fold_scores"]) == 3
    assert rec["leaderboard_submitted"] is False
    assert rec["type1_validated"] is False
    assert Path(rec["submission_path"]).exists()
    sv = rec["submission_validation"]
    assert sv["ids_match"] is True
    assert sv["finite"] is True
    # experiment record saved
    recs = list(tmp_path.glob("experiment_*.json"))
    assert len(recs) == 1
    saved = json.loads(recs[0].read_text())
    assert saved["git_commit_sha"]


def test_package_bundles_shared_source(tmp_path):
    from novartis_bc.kaggle_workflow import NotebookConfig, package_notebook
    root = Path(__file__).resolve().parents[1]
    cfg = NotebookConfig(name="baseline", notebook_path="notebooks/kaggle_baseline.ipynb", kernel_slug="novartis-bc-baseline", title="T")
    r = package_notebook(cfg, "user1", project_root=root, output_dir=tmp_path)
    assert r["success"] is True
    assert (tmp_path / "novartis_bc" / "pipeline.py").exists()
    assert (tmp_path / "novartis_bc" / "features" / "engineering.py").exists()
    assert not (tmp_path / "novartis_bc" / "__pycache__").exists()
