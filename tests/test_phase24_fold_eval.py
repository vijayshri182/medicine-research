import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_phase24_docs_exist():
    base = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase24"
    for name in [
        "PHASE24_PROTOCOL.md",
        "PHASE24_ENDPOINT_SOURCE_RECOVERY.md",
        "PHASE24_IPCW_MATHEMATICAL_REVIEW.md",
        "PHASE24_REFERENCE_IMPLEMENTATION_COMPARISON.md",
        "PHASE24_FOLD_EVALUATION.md",
        "PHASE24_TIME_DEPENDENT_AUC.md",
        "PHASE24_CALIBRATION_AND_UNCERTAINTY.md",
        "PHASE24_HORIZON_CERTIFICATION.md",
        "PHASE24_EXTERNAL_DATA_REVIEW.md",
        "PHASE24_RESEARCH_VERDICT.md",
        "PHASE24_REPRODUCIBILITY_MANIFEST.json",
    ]:
        assert (base / name).exists()


def test_phase24_fold_eval_artifact_if_present():
    p = ROOT / "artifacts/local/phase24/phase24_fold_eval.json"
    if not p.exists():
        return
    d = json.loads(p.read_text(encoding="utf-8"))
    assert d["summary_365"]["all_supported"] is True
    assert d["summary_730"]["all_supported"] is True
    assert 0 < d["summary_365"]["mean_brier"] < 1
    assert 0 < d["summary_730"]["mean_brier"] < 1
