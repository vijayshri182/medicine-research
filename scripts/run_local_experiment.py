"""Run local Novartis experiment (default execution path).

Usage:
  python scripts/run_local_experiment.py --mode baseline --data-root novartis-breastcancer
  python scripts/run_local_experiment.py --mode final --data-root novartis-breastcancer
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from novartis_bc.pipeline import PipelineConfig, run_local_experiment  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["baseline", "final"], default="baseline")
    ap.add_argument("--data-root", default="novartis-breastcancer")
    ap.add_argument("--out-dir", default="artifacts/local")
    ap.add_argument("--n-splits", type=int, default=5)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-estimators", type=int, default=200)
    args = ap.parse_args()

    cfg = PipelineConfig(
        data_root=args.data_root,
        out_dir=args.out_dir,
        n_splits=args.n_splits,
        seed=args.seed,
        mode=args.mode,
        max_estimators=args.max_estimators,
    )
    record = run_local_experiment(cfg)
    # print summary (no patient data)
    summary = {k: v for k, v in record.items() if k not in ("submission_validation",)}
    sv = record.get("submission_validation", {})
    summary["submission_validation_ok"] = bool(sv.get("ids_match")) and bool(sv.get("finite"))
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
