from pathlib import Path


def test_phase14_pruning_script_guards_and_prunes_risk_blocks():
    root = Path(__file__).resolve().parents[1]
    src = (root / "scripts" / "run_phase14_pruning.py").read_text(encoding="utf-8")
    assert "assert_no_excluded_features" in src
    for prefix in ("SAEHLG_", "CTCHLG_", "MHHLG_", "CMATC_"):
        assert prefix in src
