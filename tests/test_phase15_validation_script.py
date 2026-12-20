from pathlib import Path


def test_phase15_validation_script_has_reproducibility_and_guards():
    root = Path(__file__).resolve().parents[1]
    src = (root / "scripts" / "run_phase15_validate_pruned.py").read_text(encoding="utf-8")
    assert "assert_no_excluded_features" in src
    assert '"reproducible"' in src
    assert "penalizer_sensitivity" in src
