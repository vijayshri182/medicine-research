"""Reproducible data-audit pipeline (aggregate statistics only)."""
from __future__ import annotations

import os
from collections import Counter, defaultdict
from typing import Any, Dict, List

from .loader import (
    ID_COLUMN,
    discover_longitudinal_tables,
    load_baseline,
    load_longitudinal,
)
from .missing import all_zero_columns, missing_counts
from .schema import check_referential_integrity


def audit_baseline(rows: List[dict]) -> Dict[str, Any]:
    ids = [r[ID_COLUMN] for r in rows]
    studytype = Counter(r.get("STUDYTYPE", "") for r in rows)
    progress = Counter(r.get("PROGRESS", "") for r in rows) if "PROGRESS" in (rows[0] if rows else {}) else {}
    progressday = [float(r["PROGRESSDAY"]) for r in rows if r.get("PROGRESSDAY", "").strip() != ""] if rows and "PROGRESSDAY" in rows[0] else []
    return {
        "n_rows": len(rows),
        "n_columns": len(rows[0]) if rows else 0,
        "n_patients": len(set(ids)),
        "duplicate_ids": len(ids) - len(set(ids)),
        "studytype_counts": dict(studytype),
        "progress_counts": dict(progress),
        "progressday_min": min(progressday) if progressday else None,
        "progressday_max": max(progressday) if progressday else None,
        "progressday_mean": (sum(progressday) / len(progressday)) if progressday else None,
        "columns_with_missing": sum(1 for v in missing_counts(rows).values() if v > 0),
        "all_zero_or_all_blank_columns": all_zero_columns(rows),
        "missing_by_column": missing_counts(rows),
    }


def audit_longitudinal_table(table: str, rows: List[dict], baseline_rows: List[dict]) -> Dict[str, Any]:
    ids = [r[ID_COLUMN] for r in rows]
    mc = missing_counts(rows)
    ri = check_referential_integrity(baseline_rows, rows, table)
    return {
        "table": table,
        "n_rows": len(rows),
        "n_patients": len(set(ids)),
        "duplicate_patient_records": len(ids) - len(set(ids)) if False else (len(rows) - len(set(ids))),
        "columns_with_missing": sum(1 for v in mc.values() if v > 0),
        "missing_by_column": mc,
        "all_zero_or_all_blank_columns": all_zero_columns(rows),
        "referential_integrity": ri,
    }


def run_audit(data_root: str, split: str = "train") -> Dict[str, Any]:
    baseline = load_baseline(data_root, split)
    tables = discover_longitudinal_tables(data_root, split)
    long_audits = {}
    for t in tables:
        rows = load_longitudinal(data_root, split, t)
        long_audits[t] = audit_longitudinal_table(t, rows, baseline)
    result = {
        "data_root": os.path.abspath(data_root),
        "split": split,
        "baseline": audit_baseline(baseline),
        "longitudinal": long_audits,
        "tables_discovered": tables,
    }
    return result


def audit_to_markdown(audit: Dict[str, Any]) -> str:
    lines = []
    lines.append("# Data Quality Report (aggregate)")
    lines.append("")
    lines.append(f"- Data root: `{audit['data_root']}`")
    lines.append(f"- Split: `{audit['split']}`")
    b = audit["baseline"]
    lines.append("")
    lines.append("## Baseline")
    lines.append(f"- Rows: {b['n_rows']}")
    lines.append(f"- Columns: {b['n_columns']}")
    lines.append(f"- Patients: {b['n_patients']}")
    lines.append(f"- Duplicate IDs: {b['duplicate_ids']}")
    lines.append(f"- STUDYTYPE counts: {b['studytype_counts']}")
    if b["progress_counts"]:
        lines.append(f"- PROGRESS counts: {b['progress_counts']}")
    if b["progressday_min"] is not None:
        lines.append(f"- PROGRESSDAY range: {b['progressday_min']} – {b['progressday_max']} (mean {b['progressday_mean']:.2f})")
    lines.append(f"- Columns with any missing: {b['columns_with_missing']}")
    lines.append(f"- All-zero/all-blank columns: {len(b['all_zero_or_all_blank_columns'])}")
    lines.append("")
    lines.append("## Longitudinal tables")
    for t, a in audit["longitudinal"].items():
        lines.append(f"### {t}")
        lines.append(f"- Rows: {a['n_rows']}; patients: {a['n_patients']}")
        lines.append(f"- Columns with missing: {a['columns_with_missing']}")
        ri = a["referential_integrity"]
        lines.append(f"- Referential integrity: baseline={ri['baseline_patients']}, table={ri['long_patients']}, "
                     f"table_not_in_baseline={ri['long_not_in_baseline']}, baseline_missing_from_table={ri['baseline_missing_from_long']}")
        if a["all_zero_or_all_blank_columns"]:
            lines.append(f"- All-zero/all-blank columns: {a['all_zero_or_all_blank_columns']}")
        lines.append("")
    return "\n".join(lines)