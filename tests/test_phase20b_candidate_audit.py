import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "artifacts/kaggle/phase20b_candidate/novartis-bc-two-study-survival-blend-lb-0-71.ipynb"
META = ROOT / "artifacts/kaggle/phase20b_candidate/kernel-metadata.json"
REPORT = ROOT / "docs/research/diseases/breast-cancer/novartis-progression/phase20/PHASE20B_CANDIDATE_AUDIT.md"
ARTIFACT = ROOT / "artifacts/local/phase20b/phase20b_candidate_audit.json"


def test_phase20b_report_exists_and_has_key_sections():
    assert REPORT.exists()
    text = REPORT.read_text(encoding="utf-8")
    for token in [
        "Phase 20B",
        "Candidate identity / immutability",
        "Validation / leakage audit",
        "Comparison to frozen Phase 19.4 baseline",
        "INSUFFICIENT EVIDENCE",
        "No Kaggle submission made",
        "4a20fbf82aa06228b56f3ecf20f4262ee8deeface6bf28958d48ddfebbb97aa5",
        "goodpjw2008/novartis-bc-two-study-survival-blend-lb-0-71",
    ]:
        assert token in text


def test_phase20b_artifact_or_report_consistent():
    if not ARTIFACT.exists():
        pytest.skip("phase20b local artifact not present (run scripts/run_phase20b_candidate_audit.py)")
    payload = json.loads(ARTIFACT.read_text(encoding="utf-8"))
    assert payload["verdict"]["label"] == "INSUFFICIENT EVIDENCE"
    assert payload["verdict"]["deserves_future_submission"] is False
    assert payload["candidate"]["kernel_ref"] == "goodpjw2008/novartis-bc-two-study-survival-blend-lb-0-71"
    assert payload["candidate"]["enable_internet"] is False
    assert payload["candidate"]["dataset_sources"] == ["leoprovorov/survivalpfn-v01-offline"]
    assert payload["local_data_context"]["train_test_id_overlap"] == 0
    assert payload["static_code_findings"]["uses_test_progress_columns"] is False
    assert payload["static_code_findings"]["fits_on_train_labels"] is True
    assert payload["static_code_findings"]["writes_submission_csv"] is True
    assert payload["reproducibility"]["local_full_reproduction_feasible"] is False


def test_phase20b_static_audit_source_present_checks():
    if not NB.exists() or not META.exists():
        pytest.skip("pulled candidate notebook/metadata not present locally")
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    sys.path.insert(0, str(ROOT / "scripts"))
    # run audit functionally by importing and executing main logic pieces
    from run_phase20b_candidate_audit import sha256
    assert sha256(NB) == "4a20fbf82aa06228b56f3ecf20f4262ee8deeface6bf28958d48ddfebbb97aa5"
    assert sha256(META) == "81107efb9c40959e835149c37dd14167da8579f7bbe4f6fcb616b4a4544c2c78"
    nb = json.loads(NB.read_text(encoding="utf-8"))
    code = "\n".join("".join(c.get("source", [])) for c in nb["cells"] if c.get("cell_type") == "code")
    assert "to_csv(\"submission.csv\"" in code
    assert "load_split(\"train\")" in code
    assert "groupby(\"STUDYTYPE\")" in code
    assert "survivalpfn_v0.1.pt" in code
    assert "R = json.loads" in code
    assert "GroupKFold" not in code
