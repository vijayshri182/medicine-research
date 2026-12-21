import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = ROOT / "novartis-breastcancer"


def test_phase20_certification_report_exists():
    report = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase20/PHASE20_DATA_CERTIFICATION.md"
    assert report.exists()
    text = report.read_text(encoding="utf-8")
    for token in [
        "Phase 20",
        "Cohort definition / sizes",
        "Endpoint / censoring",
        "ID / split / leakage integrity",
        "Type 1 feasibility",
        "Type 2 baseline reproducibility",
        "frozen_feature_match=True",
    ]:
        assert token in text


def test_phase20_certification_artifact_exists():
    p = ROOT / "artifacts/local/phase20/phase20_certification.json"
    if not p.exists():
        pytest.skip("phase20 artifact not present (run scripts/run_phase20_certification.py)")
    payload = json.loads(p.read_text(encoding="utf-8"))
    cert = payload["certification"]
    repro = payload["type2_reproducibility"]
    assert cert["train_studytype_counts"] == {"2": 1146}
    assert cert["test_studytype_counts"] == {"1": 3, "2": 3}
    assert cert["id_and_split_integrity"]["overlap_count"] == 0
    assert cert["id_and_split_integrity"]["patient_level_split_ok"] is True
    assert cert["leakage"]["built_feature_count"] == 140
    assert cert["leakage"]["built_forbidden_present"] == []
    assert cert["leakage"]["built_pruned_prefix_remaining"] == []
    assert cert["type1_feasibility"]["can_validate_type1_discrimination"] is False
    assert repro["frozen_feature_match"] is True
    assert repro["repro_matches_phase18_frozen"] is True
    assert repro["leaderboard_submitted"] is False


def test_phase20_certify_function_real_data():
    if not (DATA_ROOT / "train.csv").exists():
        pytest.skip("local data not available")
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    sys.path.insert(0, str(ROOT / "scripts"))
    from run_phase20_certification import certify
    cert = certify(DATA_ROOT)
    assert cert["train_studytype_counts"] == {"2": 1146}
    assert cert["test_studytype_counts"] == {"1": 3, "2": 3}
    assert cert["type1_feasibility"]["labeled_type1_rows_in_train"] == 0
    assert cert["type1_feasibility"]["can_validate_type1_discrimination"] is False
    assert cert["id_and_split_integrity"]["patient_level_split_ok"] is True
    assert cert["leakage"]["built_feature_count"] == 140
    assert cert["leakage"]["built_forbidden_present"] == []