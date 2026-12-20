"""Kaggle workflow CLI for Novartis breast cancer progression research.

This script supports research execution (kernel push/run/download). It does NOT
submit to the competition leaderboard and blocks submission commands.

Usage examples:
  python scripts/kaggle_novartis.py verify-cli
  python scripts/kaggle_novartis.py verify-auth
  python scripts/kaggle_novartis.py verify-access
  python scripts/kaggle_novartis.py package --notebook baseline
  python scripts/kaggle_novartis.py push --notebook baseline --username <user>
  python scripts/kaggle_novartis.py status --kernel-ref <user/slug>
  python scripts/kaggle_novartis.py download --kernel-ref <user/slug> --notebook baseline
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from novartis_bc.kaggle_workflow import (  # noqa: E402
    COMPETITION_SLUG,
    collect_experiment_record,
    default_configs,
    download_kernel_output,
    get_repo_root,
    monitor_kernel,
    package_notebook,
    push_kernel,
    save_experiment_record,
    verify_auth,
    verify_cli_install,
    verify_competition_access,
    wait_for_kernel,
)


def _cfg(name: str):
    configs = default_configs()
    if name not in configs:
        raise SystemExit(f"Unknown notebook config: {name}. Choose from {list(configs)}")
    return configs[name]


def cmd_verify_cli(args):
    r = verify_cli_install(ROOT)
    print(json.dumps(r, indent=2))


def cmd_verify_auth(args):
    r = verify_auth(ROOT)
    print(json.dumps(r, indent=2))


def cmd_verify_access(args):
    r = verify_competition_access(args.competition, ROOT)
    out = {k: v for k, v in r.items() if k != "stdout"}
    out["stdout_preview"] = (r.get("stdout") or "")[:1000]
    print(json.dumps(out, indent=2))


def cmd_package(args):
    username = args.username or verify_auth(ROOT).get("username")
    if not username:
        raise SystemExit("Username required (--username or configured kaggle.json username)")
    r = package_notebook(_cfg(args.notebook), username, ROOT)
    print(json.dumps(r, indent=2))


def cmd_push(args):
    username = args.username or verify_auth(ROOT).get("username")
    if not username:
        raise SystemExit("Username required (--username or configured kaggle.json username)")
    r = push_kernel(_cfg(args.notebook), username, ROOT)
    print(json.dumps({k: v for k, v in r.items() if k != "raw"}, indent=2, default=str))
    if r.get("raw"):
        print("stderr:", (r["raw"].get("stderr") or "")[:500])


def cmd_status(args):
    r = monitor_kernel(args.kernel_ref, ROOT)
    print(json.dumps(r, indent=2, default=str))


def cmd_wait(args):
    r = wait_for_kernel(args.kernel_ref, ROOT, interval_sec=args.interval, max_duration_sec=args.max_wait)
    print(json.dumps(r, indent=2, default=str))


def cmd_download(args):
    r = download_kernel_output(args.kernel_ref, args.notebook, ROOT)
    print(json.dumps({k: v for k, v in r.items() if k != "stdout"}, indent=2, default=str))
    # save record
    cfg = _cfg(args.notebook)
    status = monitor_kernel(args.kernel_ref, ROOT)
    record = collect_experiment_record(cfg, args.kernel_ref, status, r, ROOT)
    path = save_experiment_record(record, ROOT)
    print(f"Experiment record: {path}")


def cmd_record(args):
    cfg = _cfg(args.notebook)
    status = monitor_kernel(args.kernel_ref, ROOT)
    record = collect_experiment_record(cfg, args.kernel_ref, status, None, ROOT)
    path = save_experiment_record(record, ROOT)
    print(str(path))


def main():
    p = argparse.ArgumentParser(description="Novartis Kaggle research workflow (no leaderboard submission)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("verify-cli")
    sub.add_parser("verify-auth")

    va = sub.add_parser("verify-access")
    va.add_argument("--competition", default=COMPETITION_SLUG)

    pk = sub.add_parser("package")
    pk.add_argument("--notebook", choices=["baseline", "final"], required=True)
    pk.add_argument("--username")

    pu = sub.add_parser("push")
    pu.add_argument("--notebook", choices=["baseline", "final"], required=True)
    pu.add_argument("--username")

    st = sub.add_parser("status")
    st.add_argument("--kernel-ref", required=True)

    wt = sub.add_parser("wait")
    wt.add_argument("--kernel-ref", required=True)
    wt.add_argument("--interval", type=int, default=30)
    wt.add_argument("--max-wait", type=int, default=3600)

    dl = sub.add_parser("download")
    dl.add_argument("--kernel-ref", required=True)
    dl.add_argument("--notebook", choices=["baseline", "final"], required=True)

    rc = sub.add_parser("record")
    rc.add_argument("--kernel-ref", required=True)
    rc.add_argument("--notebook", choices=["baseline", "final"], required=True)

    args = p.parse_args()
    cmds = {
        "verify-cli": cmd_verify_cli,
        "verify-auth": cmd_verify_auth,
        "verify-access": cmd_verify_access,
        "package": cmd_package,
        "push": cmd_push,
        "status": cmd_status,
        "wait": cmd_wait,
        "download": cmd_download,
        "record": cmd_record,
    }
    cmds[args.cmd](args)


if __name__ == "__main__":
    main()
