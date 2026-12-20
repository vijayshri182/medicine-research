"""Data loading utilities for the Novartis breast cancer competition.

Stdlib-only so the audit/validation layers run without pandas. A thin pandas
adapter can be added later for modelling.
"""
from __future__ import annotations

import csv
import os
from typing import Dict, Iterable, List, Optional

BASELINE_FILE = "train.csv"  # overridden by split
LONGITUDINAL_TABLES = [
    "VS", "ECOG", "ECG", "QS1", "QS2", "PriorMED", "PriorRAD", "PriorSUR",
]
TARGET_COLUMNS = ["PROGRESS", "PROGRESSDAY"]
ID_COLUMN = "USUBJID"


def _csv_path(data_root: str, *parts: str) -> str:
    return os.path.join(data_root, *parts)


def read_csv(path: str) -> List[Dict[str, str]]:
    """Read a CSV file into a list of dict rows (all values as strings)."""
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise ValueError(f"empty or headerless CSV: {path}")
        return [dict(r) for r in reader]


def split_dir_name(split: str) -> str:
    if split not in ("train", "test"):
        raise ValueError(f"split must be 'train' or 'test', got {split!r}")
    return split


def baseline_path(data_root: str, split: str) -> str:
    # train.csv / test.csv live at data root; longitudinal tables under split/
    if split == "train":
        return _csv_path(data_root, "train.csv")
    if split == "test":
        return _csv_path(data_root, "test.csv")
    raise ValueError(split)


def longitudinal_path(data_root: str, split: str, table: str) -> str:
    if table not in LONGITUDINAL_TABLES:
        raise ValueError(f"unknown longitudinal table: {table}")
    return _csv_path(data_root, split, table + ".csv")


def load_baseline(data_root: str, split: str) -> List[Dict[str, str]]:
    return read_csv(baseline_path(data_root, split))


def load_longitudinal(
    data_root: str, split: str, table: str
) -> List[Dict[str, str]]:
    return read_csv(longitudinal_path(data_root, split, table))


def discover_longitudinal_tables(data_root: str, split: str) -> List[str]:
    """Return longitudinal tables actually present on disk (dynamic discovery)."""
    d = os.path.join(data_root, split)
    if not os.path.isdir(d):
        return []
    found = []
    for name in os.listdir(d):
        if not name.lower().endswith(".csv"):
            continue
        stem = name[:-4]
        if stem in LONGITUDINAL_TABLES:
            found.append(stem)
    return sorted(found)


def discover_data_root(candidate: Optional[str] = None) -> str:
    """Resolve a data root from an explicit path or common locations."""
    if candidate:
        if os.path.isdir(candidate):
            return os.path.abspath(candidate)
        raise FileNotFoundError(candidate)
    # Common locations relative to repo
    for rel in ("novartis-breastcancer", "data/novartis-breastcancer", "data"):
        p = os.path.abspath(rel)
        if os.path.exists(os.path.join(p, "train.csv")):
            return p
    raise FileNotFoundError("could not discover competition data root")