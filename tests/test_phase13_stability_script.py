from pathlib import Path


def test_phase13_script_uses_proxy_exclusion_and_grouped_cv():
    root = Path(__file__).resolve().parents[1]
    src = (root / "scripts" / "run_phase13_stability.py").read_text(encoding="utf-8")
    assert "assert_no_excluded_features" in src
    assert "GroupKFold by USUBJID" in src
    assert "penalizer" in src
