"""Fold-contained preprocessing helpers (category mapping + imputation)."""
from __future__ import annotations

from typing import Dict, List, Tuple

try:
    import pandas as pd
except ImportError:  # pragma: no cover - pandas available in Kaggle runtime
    pd = None


def fit_category_maps(X_train: pd.DataFrame, columns: List[str]) -> Dict[str, dict]:
    """Fit category->code mapping using training data only."""
    maps = {}
    for c in columns:
        if not pd.api.types.is_numeric_dtype(X_train[c]):
            cats = pd.Categorical(X_train[c].astype(str))
            maps[c] = {v: i for i, v in enumerate(cats.categories)}
        else:
            maps[c] = {}
    return maps


def apply_category_maps(X: pd.DataFrame, maps: Dict[str, dict]) -> pd.DataFrame:
    """Apply fitted maps; unseen categories -> -1."""
    X = X.copy()
    for c, m in maps.items():
        if not m:
            continue
        X[c] = X[c].astype(str).map(m).fillna(-1).astype(int)
    return X


def fit_imputer(X_train: pd.DataFrame):
    """Fit median imputer on training data only."""
    return X_train.median(numeric_only=True)


def apply_imputer(X: pd.DataFrame, medians) -> pd.DataFrame:
    return X.copy().fillna(medians)