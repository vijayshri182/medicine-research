"""Leakage prevention: ensure targets and post-cutoff info are not used as features."""
from __future__ import annotations

from typing import Iterable, List, Set

FORBIDDEN_FEATURES = {"PROGRESS", "PROGRESSDAY"}

# Columns whose collection window is not verified as Day-99-safe.
# These are flagged (not auto-dropped) pending provenance verification.
UNVERIFIED_POST_BASELINE_CANDIDATES = {
    "SAECOUNT", "CTCCOUNT", "AEACNRIB", "MHCOUNT", "CMCOUNT",
}


def assert_no_forbidden_features(feature_columns: Iterable[str]) -> None:
    forbidden = set(feature_columns) & FORBIDDEN_FEATURES
    if forbidden:
        raise ValueError(f"forbidden target-derived features present: {sorted(forbidden)}")


def flag_unverified_features(feature_columns: Iterable[str]) -> List[str]:
    """Return feature columns that are suspected post-baseline/unverified."""
    cols = set(feature_columns)
    return sorted(cols & UNVERIFIED_POST_BASELINE_CANDIDATES)


def assert_features_allowlist(feature_columns: Iterable[str], allowed: Set[str]) -> None:
    disallowed = set(feature_columns) - set(allowed)
    if disallowed:
        raise ValueError(f"features not in approved allowlist: {sorted(disallowed)}")


def assert_patient_level_split(
    train_ids: Iterable[str], test_ids: Iterable[str]
) -> None:
    overlap = set(train_ids) & set(test_ids)
    if overlap:
        raise ValueError(f"patient ID overlap between train and test: {len(overlap)}")


def assert_day99_cutoff(days: Iterable[float], cutoff: float = 99.0) -> None:
    bad = [d for d in days if d is not None and d > cutoff]
    if bad:
        raise ValueError(f"found {len(bad)} observations beyond Day {cutoff}")