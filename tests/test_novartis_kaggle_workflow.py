import json
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from novartis_bc.kaggle_workflow import (
    COMPETITION_SLUG,
    NotebookConfig,
    collect_experiment_record,
    default_configs,
    package_notebook,
    parse_metrics_from_log,
    save_experiment_record,
    verify_auth,
    verify_cli_install,
    verify_competition_access,
)


def test_default_configs():
    cfgs = default_configs()
    assert "baseline" in cfgs and "final" in cfgs
    assert cfgs["baseline"].notebook_path.endswith("kaggle_baseline.ipynb")
    assert cfgs["final"].notebook_path.endswith("kaggle_final.ipynb")
    # must reference competition
    assert COMPETITION_SLUG


def test_competition_slug_is_official():
    assert COMPETITION_SLUG == "novartis-breastcancer"


def test_package_notebook_creates_metadata():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        # create fake notebook
        nb_dir = root / "notebooks"
        nb_dir.mkdir()
        (nb_dir / "kaggle_baseline.ipynb").write_text('{"cells":[],"metadata":{},"nbformat":4,"nbformat_minor":5}')
        src_pkg = root / "src" / "novartis_bc"
        src_pkg.mkdir(parents=True)
        (src_pkg / "__init__.py").write_text("")
        frozen = root / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"
        frozen.parent.mkdir(parents=True)
        frozen.write_text(json.dumps({"n_features": 140, "feature_names": [f"F{i:03d}" for i in range(140)]}))
        cfg = NotebookConfig(name="baseline", notebook_path="notebooks/kaggle_baseline.ipynb", kernel_slug="novartis-bc-baseline", title="T")
        r = package_notebook(cfg, "user1", project_root=root, output_dir=root / "artifacts" / "kaggle" / "baseline")
        assert r["success"] is True
        meta = json.loads((Path(r["metadata_path"])).read_text())
        assert meta["id"] == "user1/novartis-bc-baseline"
        assert meta["competition_sources"] == [COMPETITION_SLUG]
        assert meta["enable_internet"] is False
        assert meta["is_private"] is True


def test_verify_cli_install_mocked():
    with patch("novartis_bc.kaggle_workflow.check_kaggle_installed", return_value=True), \
         patch("novartis_bc.kaggle_workflow.get_kaggle_version", return_value="kaggle 1.8.0"):
        r = verify_cli_install(Path("."))
        assert r["installed"] is True
        assert r["version"] == "kaggle 1.8.0"
        assert r["install_hint"] is None

    with patch("novartis_bc.kaggle_workflow.check_kaggle_installed", return_value=False), \
         patch("novartis_bc.kaggle_workflow.get_kaggle_version", return_value=None):
        r = verify_cli_install(Path("."))
        assert r["installed"] is False
        assert r["version"] is None
        assert "kaggle>=1.8.0" in r["install_hint"]


def test_verify_auth_mocked():
    with patch("novartis_bc.kaggle_workflow.check_kaggle_installed", return_value=True), \
         patch("novartis_bc.kaggle_workflow.check_kaggle_auth", return_value=True), \
         patch("novartis_bc.kaggle_workflow.get_token_source", return_value="project .env"), \
         patch("novartis_bc.kaggle_workflow.discover_kaggle_username", return_value="u1"):
        r = verify_auth(Path("."))
        assert r["installed"] is True
        assert r["authenticated"] is True
        assert r["username"] == "u1"
        assert r["token_value"] == "NEVER DISPLAYED"


def test_verify_competition_access_mocked():
    with patch("novartis_bc.kaggle_workflow.run_kaggle_command") as mock:
        mock.return_value = {"success": True, "stdout": "name,size\ntrain.csv,1MB", "stderr": "", "returncode": 0}
        r = verify_competition_access(project_root=Path("."))
        assert r["success"] is True
        assert r["competition"] == COMPETITION_SLUG
        args = mock.call_args[0][0]
        assert args[:3] == ["competitions", "files", "-c"]
        assert "submit" not in args


def test_no_competition_submission_in_workflow():
    # ensure workflow module has no submit-to-competition usage
    import inspect
    import novartis_bc.kaggle_workflow as wf
    src = inspect.getsource(wf)
    assert "competitions submit" not in src.lower()
    assert "c submit" not in src.lower()
    # should not call kaggle competitions submit
    assert "competitions', 'submit'" not in src


def test_parse_metrics_from_log():
    log = """
Cox CV C (type-2-only): 0.6123 0.0123 [0.6, 0.62]
fold scores: [0.6, 0.62, 0.61, 0.63, 0.59]
RSF CV C (type-2-only): 0.6400 0.0100 [0.63,0.65]
"""
    m = parse_metrics_from_log(log)
    assert m["cv_mean"] == 0.6123
    assert m["model_scores"]["Cox"]["mean"] == 0.6123
    assert "RSF" in m["model_scores"]


def test_collect_and_save_record():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / ".git").mkdir()  # not a real git repo but harmless
        cfg = default_configs()["baseline"]
        status = {"status": "complete", "raw": {"stdout": "ok"}}
        rec = collect_experiment_record(cfg, "user/slug", status, None, project_root=root)
        assert rec["competition"] == COMPETITION_SLUG
        assert rec["leaderboard_submitted"] is False
        assert rec["type1_validated"] is False
        p = save_experiment_record(rec, project_root=root)
        saved = json.loads(p.read_text())
        assert saved["kernel_ref"] == "user/slug"


def test_package_missing_notebook():
    with tempfile.TemporaryDirectory() as td:
        cfg = NotebookConfig(name="x", notebook_path="nope.ipynb", kernel_slug="s", title="t")
        r = package_notebook(cfg, "u", project_root=Path(td))
        assert r["success"] is False
