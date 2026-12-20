"""Schema validation for competition tables."""
from __future__ import annotations

from typing import Dict, List, Set

from .loader import ID_COLUMN, TARGET_COLUMNS, LONGITUDINAL_TABLES

REQUIRED_BASELINE_COLUMNS = {ID_COLUMN, "STUDYTYPE"}
LONGITUDINAL_SCHEMAS = {
    "VS": ["USUBJID", "VSTESTDAY", "HRTRATE", "DIABP", "SYSBP", "WEIGHT", "HEIGHT"],
    "ECOG": ["USUBJID", "ECOGDAY", "ECOG"],
    "ECG": ["USUBJID", "ECGDAY", "QTCFTIME", "QTINTERV", "QTINTERCAT", "QRSINTERV", "PRINTERV", "RRINTERV", "EGHEARTRAT"],
    "QS1": ["USUBJID", "QSDAY", "SCORE1", "SCORE2", "SCORE3"],
    "QS2": ["USUBJID", "QSDAY", "SCORE4", "SCORE5"],
    "PriorMED": ["USUBJID", "PTMEDNAM", "PTMEDSTARTDAY", "PTMEDENDDAY", "PTMEDSET", "PTMEDBRESP", "PTMEDREAS"],
    "PriorRAD": ["USUBJID", "RADIOSTARTDAY", "RADIOENDDAY", "RADIOSET", "RADIOLOC"],
    "PriorSUR": ["USUBJID", "SURGERYDAY", "SURGERYRESIDIS"],
}


class SchemaError(ValueError):
    pass


def _fieldnames(rows: List[Dict[str, str]]) -> List[str]:
    if not rows:
        return []
    return list(rows[0].keys())


def validate_baseline(rows: List[Dict[str, str]], split: str) -> None:
    cols = set(_fieldnames(rows))
    if not cols:
        raise SchemaError("baseline has no columns")
    if ID_COLUMN not in cols:
        raise SchemaError(f"baseline missing {ID_COLUMN}")
    if "STUDYTYPE" not in cols:
        raise SchemaError("baseline missing STUDYTYPE")
    # uniqueness of IDs
    ids = [r[ID_COLUMN] for r in rows]
    if len(ids) != len(set(ids)):
        raise SchemaError("duplicate USUBJID in baseline")
    if any(not i for i in ids):
        raise SchemaError("blank USUBJID in baseline")
    if split == "train":
        for c in TARGET_COLUMNS:
            if c not in cols:
                raise SchemaError(f"train baseline missing target {c}")
    if split == "test":
        for c in TARGET_COLUMNS:
            if c in cols:
                raise SchemaError(f"test baseline unexpectedly contains target {c}")


def validate_longitudinal(table: str, rows: List[Dict[str, str]]) -> None:
    if table not in LONGITUDINAL_SCHEMAS:
        raise SchemaError(f"unknown longitudinal table {table}")
    cols = set(_fieldnames(rows))
    expected = set(LONGITUDINAL_SCHEMAS[table])
    missing = expected - cols
    if missing:
        raise SchemaError(f"{table} missing columns: {sorted(missing)}")
    if ID_COLUMN not in cols:
        raise SchemaError(f"{table} missing {ID_COLUMN}")
    # IDs may repeat (multiple records); just ensure non-blank
    if any(not r.get(ID_COLUMN, "").strip() for r in rows):
        raise SchemaError(f"{table} has blank USUBJID")


def validate_train_test_alignment(train_rows, test_rows) -> None:
    """Train and test baseline feature columns must align (targets excluded)."""
    train_cols = set(_fieldnames(train_rows))
    test_cols = set(_fieldnames(test_rows))
    train_features = train_cols - set(TARGET_COLUMNS)
    if train_features != test_cols:
        extra = sorted(train_features - test_cols)
        missing = sorted(test_cols - train_features)
        raise SchemaError(
            f"train/test feature mismatch: extra={extra}, missing={missing}"
        )


def check_referential_integrity(baseline_rows, long_rows, table) -> dict:
    base_ids = {r[ID_COLUMN] for r in baseline_rows}
    long_ids = {r[ID_COLUMN] for r in long_rows}
    return {
        "table": table,
        "baseline_patients": len(base_ids),
        "long_patients": len(long_ids),
        "long_not_in_baseline": len(long_ids - base_ids),
        "baseline_missing_from_long": len(base_ids - long_ids),
    }