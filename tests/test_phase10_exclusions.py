import pytest

from novartis_bc.pipeline import (
    EXCLUDED_FROM_PRIMARY,
    MISSINGNESS_RISK_PROXIES,
    UNVERIFIED,
    PipelineConfig,
    assert_no_excluded_features,
    build_feature_frames,
    get_excluded_features,
)


def test_excluded_sets_cover_required_columns():
    required_proxies = {
        "HISTGRAD",
        "RECSTATUS1", "RECSTATUS2", "RECSTATUS3",
        "META",
        "METALOC1", "METALOC2", "METALOC3", "METALOC4", "METALOC5", "METALOC6",
    }
    assert required_proxies == MISSINGNESS_RISK_PROXIES
    assert UNVERIFIED.issubset(EXCLUDED_FROM_PRIMARY)
    assert required_proxies.issubset(EXCLUDED_FROM_PRIMARY)


def test_primary_config_defaults_to_excluding_risk_features():
    cfg = PipelineConfig(data_root="novartis-breastcancer")
    assert cfg.include_excluded_for_audit is False
    excluded = get_excluded_features(cfg.include_excluded_for_audit)
    assert "HISTGRAD" in excluded
    assert "RECSTATUS1" in excluded
    assert "META" in excluded
    assert "METALOC6" in excluded
    assert "SAECOUNT" in excluded


def test_assert_no_excluded_features_raises():
    assert_no_excluded_features(["AGEGROUP", "STAGEBSL"], include_excluded_for_audit=False)
    with pytest.raises(ValueError, match="Excluded features present"):
        assert_no_excluded_features(["AGEGROUP", "HISTGRAD", "META"], include_excluded_for_audit=False)


def test_build_feature_frames_excludes_primary_risk_columns():
    from pathlib import Path
    data_root = Path(__file__).resolve().parents[1] / "novartis-breastcancer"
    if not (data_root / "train.csv").exists():
        pytest.skip("data not available")
    cfg = PipelineConfig(data_root=str(data_root), mode="baseline", include_excluded_for_audit=False)
    bundle = build_feature_frames(cfg)
    cols = set(bundle["feature_cols"])
    bad = cols & EXCLUDED_FROM_PRIMARY
    assert not bad, f"excluded features leaked into primary pipeline: {sorted(bad)}"
    # sanity: some expected baseline columns remain
    assert "AGEGROUP" in cols or "STUDYTYPE" in cols


def test_build_feature_frames_audit_mode_includes_proxies_but_still_blocks_unverified():
    from pathlib import Path
    data_root = Path(__file__).resolve().parents[1] / "novartis-breastcancer"
    if not (data_root / "train.csv").exists():
        pytest.skip("data not available")
    cfg = PipelineConfig(data_root=str(data_root), mode="baseline", include_excluded_for_audit=True)
    bundle = build_feature_frames(cfg)
    cols = set(bundle["feature_cols"])
    # proxies available for audit comparison
    assert "HISTGRAD" in cols
    assert "META" in cols
    # unverified still blocked
    assert not (cols & UNVERIFIED)


def test_normalize_dtypes_makes_numeric_like_object_columns_numeric():
    import pandas as pd
    from novartis_bc.pipeline import _normalize_dtypes

    df = pd.DataFrame({
        "a": ["1", "2", "3"],
        "b": [1.0, 2.0, None],
        "c": ["x", "y", "z"],
        "d": ["0", "1", ""],
    })
    out = _normalize_dtypes(df)
    assert pd.api.types.is_numeric_dtype(out["a"])
    assert pd.api.types.is_numeric_dtype(out["b"])
    assert not pd.api.types.is_numeric_dtype(out["c"])
    assert pd.api.types.is_numeric_dtype(out["d"])
