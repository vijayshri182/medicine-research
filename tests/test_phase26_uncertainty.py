import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_phase26_docs_exist():
    base = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase26"
    for name in [
        "PHASE26_PROTOCOL.md",
        "PHASE26_PHASE25_REPRODUCTION.md",
        "PHASE26_BOOTSTRAP_DESIGN.md",
        "PHASE26_PAIRED_UNCERTAINTY_RESULTS.md",
        "PHASE26_IPCW_INDEPENDENT_VALIDATION.md",
        "PHASE26_TIME_DEPENDENT_AUC.md",
        "PHASE26_CALIBRATION_ASSESSMENT.md",
        "PHASE26_ROBUSTNESS_ANALYSIS.md",
        "PHASE26_ENDPOINT_AND_EXTERNAL_VALIDATION.md",
        "PHASE26_RESEARCH_VERDICT.md",
        "PHASE26_REPRODUCIBILITY_MANIFEST.json",
    ]:
        assert (base / name).exists()


def test_phase26_results_if_present():
    p = ROOT / "artifacts/local/phase26/phase26_uncertainty.json"
    if not p.exists():
        return
    d = json.loads(p.read_text(encoding="utf-8"))
    r365 = d["reproduction_phase25"]["365"]
    assert abs(r365["mean_delta"] - (-0.0015821393981787113)) < 1e-9
    b365 = d["oof_paired_bootstrap"]["365"]
    assert b365["n_boot_success"] == 500
    assert b365["ci95_hi"] < 0
    b730 = d["oof_paired_bootstrap"]["730"]
    assert b730["ci95_hi"] < 0
