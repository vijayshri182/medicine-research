"""Reproducible data-audit entrypoint.

Usage:
    python scripts/run_data_audit.py --data-root novartis-breastcancer --split train --out research/diseases/breast-cancer/novartis-progression/data-quality-report.md
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from novartis_bc.data.audit import run_audit, audit_to_markdown


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-root", default="novartis-breastcancer")
    ap.add_argument("--split", default="train", choices=["train", "test"])
    ap.add_argument("--out", default=None)
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    audit = run_audit(args.data_root, args.split)
    md = audit_to_markdown(audit)
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write(md)
        print(f"wrote {args.out}")
    else:
        print(md)
    if args.json:
        os.makedirs(os.path.dirname(os.path.abspath(args.json)), exist_ok=True)
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(audit, fh, indent=2, default=str)
        print(f"wrote {args.json}")


if __name__ == "__main__":
    main()