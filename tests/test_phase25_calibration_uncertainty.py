import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_phase25_docs_exist():
    base = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase25"
    for name in [
        "PHASE25_PROTOCOL.md",
        "PHASE25_BASELINE_SPECIFICATION.md",
        "PHASE25_FOLD_COMPARISON.md",
        "PHASE25_CALIBRATION_REPORT.md",
        "PHASE25_UNCERTAINTY_REPORT.md",
        "PHASE25_TIME_DEPENDENT_AUC.md",
        "PHASE25_PREDICTION_DIAGNOSTICS.md",
        "PHASE25_LIMITATIONS.md",
        "PHASE25_RESEARCH_VERDICT.md",
        "PHASE25_REPRODUCIBILITY_MANIFEST.json",
    ]:
        assert (base / name).exists()


def test_phase25_results_if_present():
    p = ROOT / "artifacts/local/phase25/phase25_results.json"
    if not p.exists():
        return
    d = json.loads(p.read_text(encoding="utf-8"))
    s365 = d["summary"]["365"]
    s730 = d["summary"]["730"]
    assert s365["all_supported"] is True
    assert s730["all_supported"] is True
    assert s365["mean_delta_cox_minus_km"] < 0
    assert s365["folds_cox_better"] >= 4
    assert d["diagnostics"]["monotonicity_violations_730_gt_365"] == 0
