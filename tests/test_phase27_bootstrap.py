import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_phase27_docs_exist():
    base = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase27"
    for name in [
        "PHASE27_PROTOCOL.md",
        "PHASE27_REFERENCE_REPRODUCTION.md",
        "PHASE27_FULL_PIPELINE_BOOTSTRAP_DESIGN.md",
        "PHASE27_BOOTSTRAP_RESULTS.md",
        "PHASE27_CALIBRATION_REPORT.md",
        "PHASE27_IPCW_INDEPENDENT_VALIDATION.md",
        "PHASE27_TIME_DEPENDENT_AUC.md",
        "PHASE27_PATIENT_INFLUENCE_ANALYSIS.md",
        "PHASE27_ROBUSTNESS_REPORT.md",
        "PHASE27_ENDPOINT_AND_EXTERNAL_VALIDATION.md",
        "PHASE27_RESEARCH_VERDICT.md",
        "PHASE27_REPRODUCIBILITY_MANIFEST.json",
    ]:
        assert (base / name).exists()


def test_phase27_bootstrap_artifact_if_present():
    p = ROOT / "artifacts/local/phase27/phase27_bootstrap.json"
    if not p.exists():
        return
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["n_success_total"] == 200
    assert d["n_failed_total"] == 0
    assert abs(d["reference_reproduction_cv"]["365"]["mean_delta"] - (-0.0015821393981787113)) < 1e-9
