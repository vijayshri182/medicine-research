import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase21/PHASE21_RESEARCH_REPORT.md"
PROTOCOL = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase21/PHASE21_PROTOCOL.md"
MANIFEST = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase21/PHASE21_REPRODUCIBILITY_MANIFEST.json"
RESULTS = ROOT / "artifacts/local/phase21/phase21_results.json"
DATA_ROOT = ROOT / "novartis-breastcancer"


def test_phase21_docs_exist():
    assert REPORT.exists()
    assert PROTOCOL.exists()
    assert MANIFEST.exists()
    text = REPORT.read_text(encoding="utf-8")
    for token in [
        "Phase 21",
        "Read-only Kaggle submission status",
        "60213026",
        "0.64",
        "GroupKFold by USUBJID",
        "cox_frozen_phase19_4_reference",
        "Blocked / not executed",
        "No Kaggle submission made",
    ]:
        assert token in text


def test_phase21_results_artifact_if_present():
    if not RESULTS.exists():
        pytest.skip("phase21 results artifact not present (run scripts/run_phase21_research.py)")
    payload = json.loads(RESULTS.read_text(encoding="utf-8"))
    assert payload["submission_status_readonly"]["submission_ref"] == "60213026"
    assert payload["submission_status_readonly"]["public_score"] == 0.64
    assert payload["submission_status_readonly"]["status"] == "SubmissionStatus.COMPLETE"
    names = [c["name"] for c in payload["candidates"]]
    assert "cox_frozen_phase19_4_reference" in names
    assert "cox_elastic_net_l1_0_5" in names
    assert "cox_lasso_l1_1_0" in names
    assert "rsf_sksurv" in names
    ref = next(c for c in payload["candidates"] if c["name"] == "cox_frozen_phase19_4_reference")
    assert ref["executed"] is True
    assert abs(ref["cv_mean_cindex_type2"] - 0.5772549857852112) < 1e-9
    assert ref["n_features"] == 140
    blocked = [c for c in payload["candidates"] if not c.get("executed")]
    assert blocked
    assert payload["selection_decision"]["blend_performed"] is False


def test_phase21_bundle_builder_real_data():
    if not (DATA_ROOT / "train.csv").exists():
        pytest.skip("local data not available")
    sys.path.insert(0, str(ROOT / "src"))
    sys.path.insert(0, str(ROOT / "scripts"))
    from run_phase21_research import build_bundle_for_representation, dep_available, blocked_candidate
    b = build_bundle_for_representation("frozen_pruned_140")
    assert b["X_raw"].shape[1] == 140
    assert len(b["feature_cols"]) == 140
    assert b["X_raw"].shape[0] == 1146
    assert isinstance(dep_available("lifelines"), bool)
    blk = blocked_candidate("x", "random_survival_forest", "missing", ["sksurv"])
    assert blk["executed"] is False
    assert blk["missing_dependencies"] == ["sksurv"]
