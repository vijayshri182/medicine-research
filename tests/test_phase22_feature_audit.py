import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase22"
RESULTS = ROOT / "artifacts/local/phase22/phase22_results.json"
INV = ROOT / "artifacts/local/phase22/phase22_feature_inventory.json"
DATA_ROOT = ROOT / "novartis-breastcancer"


def test_phase22_docs_exist():
    for name in ["PHASE22_PROTOCOL.md","PHASE22_FEATURE_PROVENANCE.md","PHASE22_LEAKAGE_AUDIT.md","PHASE22_EXPERIMENT_RESULTS.md","PHASE22_ROBUSTNESS_REPORT.md","PHASE22_RESEARCH_VERDICT.md","PHASE22_REPRODUCIBILITY_MANIFEST.json"]:
        assert (DOC / name).exists()
    verdict = (DOC / "PHASE22_RESEARCH_VERDICT.md").read_text(encoding="utf-8")
    assert "NOT PROMOTABLE" in verdict
    assert "No Kaggle submission" in (DOC / "PHASE22_EXPERIMENT_RESULTS.md").read_text(encoding="utf-8")


def test_phase22_results_artifact_if_present():
    if not RESULTS.exists():
        pytest.skip("phase22 results artifact not present")
    payload = json.loads(RESULTS.read_text(encoding="utf-8"))
    assert payload["inventory_summary"]["audit_feature_count"] == 414
    names = [e["name"] for e in payload["experiments"]]
    for expected in ["A_frozen_140_reference","C_all_engineered_414_audit","J_visit_schedule_only_diagnostic","S4_audit_minus_schedule_missingness_proxy_sparse","L_clean_eligible_combined"]:
        assert expected in names
    ref = next(e for e in payload["experiments"] if e["name"] == "A_frozen_140_reference")
    assert abs(ref["cv_mean_cindex_type2"] - 0.5772549857852112) < 1e-9
    s4 = next(e for e in payload["experiments"] if e["name"] == "S4_audit_minus_schedule_missingness_proxy_sparse")
    clean = next(e for e in payload["experiments"] if e["name"] == "L_clean_eligible_combined")
    assert s4["cv_mean_cindex_type2"] < ref["cv_mean_cindex_type2"] + 0.005
    assert clean["n_features"] <= 120


def test_phase22_inventory_complete_and_safe():
    if not INV.exists():
        pytest.skip("phase22 inventory not present")
    inv = json.loads(INV.read_text(encoding="utf-8"))
    assert len(inv) == 414
    features = [r["feature"] for r in inv]
    assert len(features) == len(set(features))
    assert "USUBJID" not in features
    assert "PROGRESS" not in features
    assert "PROGRESSDAY" not in features
    eligs = {r["eligibility"] for r in inv}
    assert eligs.issubset({"ELIGIBLE","CONDITIONAL","AUDIT_ONLY","EXCLUDED","UNKNOWN"})
    # schedule/missingness flags present
    assert any(r["schedule_dependent"] == "yes" for r in inv)
    assert any(r["group"] == "missingness_indicator" for r in inv)


def test_phase22_classification_rules_real_data():
    if not (DATA_ROOT / "train.csv").exists():
        pytest.skip("local data not available")
    sys.path.insert(0, str(ROOT / "src"))
    sys.path.insert(0, str(ROOT / "scripts"))
    from run_phase22_feature_audit import classify_feature, build_rep
    train = pd.read_csv(DATA_ROOT / "train.csv")
    b = build_rep("C_all_engineered_414_audit")
    inv = [classify_feature(f, train) for f in b["feature_cols"]]
    assert len(inv) == len(b["feature_cols"])
    # known audit-only/proxy examples
    by = {r["feature"]: r for r in inv}
    assert by["HISTGRAD"]["eligibility"] == "AUDIT_ONLY"
    assert by["METALOC1"]["eligibility"] == "AUDIT_ONLY"
    # engineered schedule
    assert any(r["schedule_dependent"] == "yes" and r["feature"].endswith("_n_obs") for r in inv)
    # no identifier
    assert all(r["identifier_risk"] != "yes" for r in inv)
