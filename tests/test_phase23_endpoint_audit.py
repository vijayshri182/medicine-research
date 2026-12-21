import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_phase23_docs_exist():
    base = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase23"
    for name in [
        "PHASE23_PROTOCOL.md",
        "PHASE23_FEATURE_VERSION_RECONCILIATION.md",
        "PHASE23_ENDPOINT_CERTIFICATION.md",
        "PHASE23_CENSORING_AUDIT.md",
        "PHASE23_HORIZON_ASSESSMENT.md",
        "PHASE23_SURVIVAL_METRICS.md",
        "PHASE23_VALIDATION_REVIEW.md",
        "PHASE23_EXTERNAL_DATA_FEASIBILITY.md",
        "PHASE23_RESEARCH_VERDICT.md",
        "PHASE23_REPRODUCIBILITY_MANIFEST.json",
    ]:
        assert (base / name).exists()


def test_phase23_audit_artifact_if_present():
    p = ROOT / "artifacts/local/phase23/phase23_endpoint_audit.json"
    if not p.exists():
        return
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["train_rows"] == 1146
    assert d["events"] == 606
    assert d["censored"] == 540
    assert len(d["horizons"]) == 5
