"""Submission file validation."""
from __future__ import annotations

import csv
import math
import os
from typing import List


REQUIRED_COLUMNS = ["USUBJID", "prediction"]


def validate_submission(path: str, expected_ids: List[str]) -> dict:
    if not os.path.exists(path):
        raise FileNotFoundError(path)
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != REQUIRED_COLUMNS:
            raise ValueError(f"expected columns {REQUIRED_COLUMNS}, got {reader.fieldnames}")
        rows = list(reader)
    if len(rows) != len(expected_ids):
        raise ValueError(f"row count {len(rows)} != expected {len(expected_ids)}")
    ids = [r["USUBJID"] for r in rows]
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate USUBJID in submission")
    if ids != list(expected_ids):
        if set(ids) != set(expected_ids):
            raise ValueError("submission IDs do not match expected test IDs")
        raise ValueError("submission ID order does not match expected test order")
    preds = []
    for r in rows:
        try:
            v = float(r["prediction"])
        except (ValueError, TypeError):
            raise ValueError(f"non-numeric prediction for {r['USUBJID']}")
        if not math.isfinite(v):
            raise ValueError(f"non-finite prediction for {r['USUBJID']}")
        preds.append(v)
    return {"n_rows": len(rows), "finite": True, "ids_match": ids == list(expected_ids)}


def write_submission(path: str, ids: List[str], preds: List[float]) -> None:
    if len(ids) != len(preds):
        raise ValueError("ids and preds length mismatch")
    if len(set(ids)) != len(ids):
        raise ValueError("duplicate USUBJID")
    for p in preds:
        if not isinstance(p, (int, float)) or not math.isfinite(float(p)):
            raise ValueError("non-finite prediction")
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(REQUIRED_COLUMNS)
        for i, p in zip(ids, preds):
            w.writerow([i, p])