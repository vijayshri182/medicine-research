import json
from pathlib import Path


def test_phase18_frozen_feature_list_matches_runner_variant():
    root = Path(__file__).resolve().parents[1]
    frozen = json.loads((root / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json").read_text(encoding="utf-8"))
    assert frozen["n_features"] == 140
    names = frozen["feature_names"]
    assert len(names) == 140
    assert "STUDYTYPE" in names
    assert "HISTGRAD" not in names
    assert not [n for n in names if n.startswith("SAEHLG_")]
    assert not [n for n in names if n.startswith("CMATC_")]


def test_phase18_report_classification_files_exist():
    root = Path(__file__).resolve().parents[1]
    p = root / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FINAL_SCIENTIFIC_VALIDATION.md"
    s = p.read_text(encoding="utf-8")
    assert "Internally validated candidate" in s
    assert "No submission performed" in s
