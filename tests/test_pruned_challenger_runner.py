from pathlib import Path


def test_pruned_challenger_runner_has_guards_and_validation():
    root = Path(__file__).resolve().parents[1]
    src = (root / "scripts" / "run_pruned_challenger.py").read_text(encoding="utf-8")
    assert "prune_uncertain_categories=True" in src
    assert "assert_no_excluded_features" in src
    assert "validate_submission" in src
    assert "leaderboard_submitted\": False" in src
