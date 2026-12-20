"""Leakage prevention: ensure targets and post-cutoff info are not used as features."""
from __future__ import annotations

from typing import Iterable, List, Set

FORBIDDEN_FEATURES = {"PROGRESS", "PROGRESSDAY"}


def assert_no_forbidden_features(feature_columns: Iterable[str]) -> None:
    forbidden = set(feature_columns) & FORBIDDEN_FEATURES
    if forbidden:
        raise ValueError(f"forbidden target-derived features present: {sorted(forbidden)}")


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