"""Missing-value analysis helpers (aggregate only)."""
from __future__ import annotations

from typing import Dict, List


def missing_counts(rows: List[dict]) -> Dict[str, int]:
    if not rows:
        return {}
    cols = list(rows[0].keys())
    out = {}
    for c in cols:
        out[c] = sum(1 for r in rows if r.get(c, "").strip() == "")
    return out


def all_zero_columns(rows: List[dict]) -> List[str]:
    """Columns whose every non-missing value is '0' (or blank)."""
    if not rows:
        return []
    cols = list(rows[0].keys())
    out = []
    for c in cols:
        vals = [r.get(c, "").strip() for r in rows]
        nonblank = [v for v in vals if v != ""]
        if nonblank and all(v == "0" for v in nonblank):
            out.append(c)
        # also flag columns with all blank
        if not nonblank:
            out.append(c)
    return sorted(set(out))


def missingness_summary(rows: List[dict]) -> dict:
    n = len(rows)
    mc = missing_counts(rows)
    return {
        "n_rows": n,
        "n_columns": len(rows[0]) if rows else 0,
        "columns_with_missing": sum(1 for v in mc.values() if v > 0),
        "missing_by_column": mc,
    }