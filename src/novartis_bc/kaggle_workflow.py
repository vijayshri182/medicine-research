"""Novartis breast cancer progression - Kaggle workflow.

Competition-specific behavior lives here. Generic Kaggle CLI operations are in
`kaggle_client.client`.

Safety:
- No competition submission commands.
- No secrets printed.
- No patient-level data committed.
- Offline-compatible notebook execution (notebooks do not require internet).
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from kaggle_client.client import (
    check_kaggle_auth,
    check_kaggle_installed,
    create_kernel_metadata,
    discover_kaggle_username,
    get_kernel_output,
    get_kaggle_version,
    get_token_source,
    poll_kernel_status,
    prepare_notebook,
    redact_credentials,
    run_kaggle_command,
    safe_extract_zip,
    submit_notebook,
    check_kernel_status,
)

COMPETITION_SLUG = "novartis-breastcancer"
COMPETITION_NAME = "Novartis - Breast Cancer Progression Prediction"


@dataclass
class NotebookConfig:
    name: str  # baseline|final
    notebook_path: str  # repo-relative
    kernel_slug: str
    title: str
    code_file: str = "notebook.ipynb"


def default_configs() -> Dict[str, NotebookConfig]:
    return {
        "baseline": NotebookConfig(
            name="baseline",
            notebook_path="notebooks/kaggle_baseline.ipynb",
            kernel_slug="novartis-bc-baseline",
            title="Novartis BC Baseline",
        ),
        "final": NotebookConfig(
            name="final",
            notebook_path="notebooks/kaggle_final.ipynb",
            kernel_slug="novartis-bc-final",
            title="Novartis BC Final",
        ),
    }


def get_repo_root(project_root: Optional[Path] = None) -> Path:
    return Path(project_root) if project_root else Path(__file__).resolve().parents[2]


def get_git_sha(repo_root: Path) -> str:
    try:
        r = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=str(repo_root),
            capture_output=True,
            text=True,
            timeout=10,
        )
        if r.returncode == 0:
            return r.stdout.strip()
    except Exception:
        pass
    return "unknown"


def verify_cli_install(project_root: Optional[Path] = None) -> Dict[str, Any]:
    """Credential-free, standalone check that the Kaggle CLI is installed.

    Kept separate from authentication and competition-access checks so a
    missing CLI is never conflated with missing credentials.
    """
    installed = check_kaggle_installed()
    return {
        "installed": installed,
        "version": get_kaggle_version() if installed else None,
        "install_hint": None if installed else 'pip install "kaggle>=1.8.0"',
    }


def verify_auth(project_root: Optional[Path] = None) -> Dict[str, Any]:
    root = get_repo_root(project_root)
    installed = check_kaggle_installed()
    authed = check_kaggle_auth(root)
    source = get_token_source(root)
    username = discover_kaggle_username(root) if authed else None
    return {
        "installed": installed,
        "authenticated": authed,
        "token_source": source,
        "username": username,
        "token_value": "NEVER DISPLAYED",
    }


def verify_competition_access(
    competition: str = COMPETITION_SLUG,
    project_root: Optional[Path] = None,
) -> Dict[str, Any]:
    """Read-only competition access check. Does NOT submit."""
    root = get_repo_root(project_root)
    # List competition files (read-only)
    result = run_kaggle_command(
        ["competitions", "files", "-c", competition],
        project_root=root,
        timeout=60,
    )
    return {
        "competition": competition,
        "success": result["success"],
        "stdout": result.get("stdout", ""),
        "stderr": result.get("stderr", ""),
        "returncode": result.get("returncode"),
    }


def package_notebook(
    config: NotebookConfig,
    username: str,
    project_root: Optional[Path] = None,
    output_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    root = get_repo_root(project_root)
    template = root / config.notebook_path
    if not template.exists():
        return {"success": False, "error": f"Notebook not found: {template}"}

    src_pkg = root / "src" / "novartis_bc"
    if not src_pkg.exists():
        return {"success": False, "error": f"Bundled source package missing: {src_pkg}"}

    # Phase 19: bundle frozen feature metadata (config only, no patient data).
    frozen_src = root / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"
    if not frozen_src.exists():
        return {"success": False, "error": f"Frozen feature JSON missing: {frozen_src}"}
    try:
        frozen_data = json.loads(frozen_src.read_text(encoding="utf-8"))
    except Exception as e:
        return {"success": False, "error": f"Frozen feature JSON is invalid: {e}"}
    feature_names = frozen_data.get("feature_names") if isinstance(frozen_data, dict) else None
    if (
        not isinstance(frozen_data, dict)
        or frozen_data.get("n_features") != 140
        or not isinstance(feature_names, list)
        or len(feature_names) != 140
        or not all(isinstance(name, str) for name in feature_names)
    ):
        return {"success": False, "error": "Frozen feature JSON must have n_features==140 and a feature_names list of 140 strings"}

    if output_dir is None:
        output_dir = root / "artifacts" / "kaggle" / config.name
    output_dir.mkdir(parents=True, exist_ok=True)

    notebook_out = output_dir / config.code_file
    prepare_notebook(template, notebook_out)

    # Bundle shared source package so notebook can import it (no duplicated research logic).
    dst_pkg = output_dir / "novartis_bc"
    if dst_pkg.exists():
        shutil.rmtree(dst_pkg)
    shutil.copytree(src_pkg, dst_pkg, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if not dst_pkg.exists():
        return {"success": False, "error": f"Bundled source package missing after copy: {dst_pkg}"}

    frozen_out = output_dir / "phase18_frozen_features.json"
    shutil.copyfile(frozen_src, frozen_out)
    # Also copy into bundled package for runtime robustness on Kaggle.
    pkg_frozen_out = dst_pkg / "phase18_frozen_features.json"
    shutil.copyfile(frozen_src, pkg_frozen_out)
    try:
        copied_frozen = json.loads(frozen_out.read_text(encoding="utf-8"))
        copied_pkg_frozen = json.loads(pkg_frozen_out.read_text(encoding="utf-8"))
    except Exception as e:
        return {"success": False, "error": f"Copied frozen feature JSON is invalid: {e}"}
    copied_names = copied_frozen.get("feature_names") if isinstance(copied_frozen, dict) else None
    copied_pkg_names = copied_pkg_frozen.get("feature_names") if isinstance(copied_pkg_frozen, dict) else None
    valid = (
        isinstance(copied_frozen, dict)
        and copied_frozen.get("n_features") == 140
        and isinstance(copied_names, list)
        and len(copied_names) == 140
        and all(isinstance(name, str) for name in copied_names)
    )
    valid_pkg = (
        isinstance(copied_pkg_frozen, dict)
        and copied_pkg_frozen.get("n_features") == 140
        and isinstance(copied_pkg_names, list)
        and len(copied_pkg_names) == 140
        and all(isinstance(name, str) for name in copied_pkg_names)
    )
    if not valid or not valid_pkg:
        return {"success": False, "error": "Copied frozen feature JSON must have n_features==140 and a feature_names list of 140 strings"}

    meta_path = create_kernel_metadata(
        output_dir=output_dir,
        title=config.title,
        slug=config.kernel_slug,
        username=username,
        code_file=config.code_file,
        enable_gpu=False,
        enable_internet=False,
        is_private=True,
        competition_sources=[COMPETITION_SLUG],
    )

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    return {
        "success": True,
        "output_dir": str(output_dir),
        "notebook_path": str(notebook_out),
        "metadata_path": str(meta_path),
        "kernel_ref": meta["id"],
        "competition_sources": meta["competition_sources"],
        "internet_enabled": meta["enable_internet"],
        "bundled_source": str(dst_pkg),
        "frozen_features_path": str(frozen_out),
    }


def push_kernel(
    config: NotebookConfig,
    username: str,
    project_root: Optional[Path] = None,
    output_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    root = get_repo_root(project_root)
    pkg = package_notebook(config, username, root, output_dir)
    if not pkg["success"]:
        return pkg
    result = submit_notebook(Path(pkg["output_dir"]), project_root=root)
    result["kernel_ref"] = pkg["kernel_ref"]
    result["output_dir"] = pkg["output_dir"]
    return result


def monitor_kernel(kernel_ref: str, project_root: Optional[Path] = None) -> Dict[str, Any]:
    return check_kernel_status(kernel_ref, project_root=get_repo_root(project_root))


def wait_for_kernel(
    kernel_ref: str,
    project_root: Optional[Path] = None,
    interval_sec: int = 30,
    max_duration_sec: int = 3600,
) -> Dict[str, Any]:
    return poll_kernel_status(
        kernel_ref,
        project_root=get_repo_root(project_root),
        interval_sec=interval_sec,
        max_duration_sec=max_duration_sec,
    )


def download_kernel_output(
    kernel_ref: str,
    config_name: str,
    project_root: Optional[Path] = None,
    output_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    root = get_repo_root(project_root)
    if output_dir is None:
        output_dir = root / "artifacts" / "kaggle" / config_name / "output"
    result = get_kernel_output(kernel_ref, output_dir, project_root=root)
    # Extract zips if any
    extracted = []
    for z in Path(output_dir).glob("*.zip"):
        ex = safe_extract_zip(z, Path(output_dir) / "extracted")
        extracted.append({"zip": z.name, **ex})
    result["output_dir"] = str(output_dir)
    result["extractions"] = extracted
    return result


def parse_metrics_from_log(log_text: str) -> Dict[str, Any]:
    """Best-effort parse of CV metrics from kernel log/output."""
    metrics: Dict[str, Any] = {"fold_scores": [], "cv_mean": None, "cv_std": None, "model_scores": {}}
    # fold scores like [0.6, 0.7, ...]
    for m in re.finditer(r"fold scores:\s*(\[[^\]]+\])", log_text):
        try:
            metrics["fold_scores"].append(json.loads(m.group(1)))
        except Exception:
            pass
    # CV C-index (type-2-only): mean std [scores]
    for m in re.finditer(r"CV C[^:\n]*:\s*([0-9.]+)\s*(?:\+/-)?\s*([0-9.]*)", log_text):
        try:
            if metrics["cv_mean"] is None:
                metrics["cv_mean"] = float(m.group(1))
                if m.group(2):
                    metrics["cv_std"] = float(m.group(2))
        except Exception:
            pass
    # per-model lines
    for m in re.finditer(r"(Cox|RSF|GBSA|EXPERIMENTAL[^\n:]+) CV C[^:]*:\s*([0-9.]+)\s*(?:\+/-)?\s*([0-9.]*)", log_text):
        name = m.group(1).strip()
        metrics["model_scores"][name] = {"mean": float(m.group(2)), "std": float(m.group(3)) if m.group(3) else None}
    return metrics


def collect_experiment_record(
    config: NotebookConfig,
    kernel_ref: str,
    status: Dict[str, Any],
    download: Optional[Dict[str, Any]] = None,
    project_root: Optional[Path] = None,
) -> Dict[str, Any]:
    root = get_repo_root(project_root)
    record: Dict[str, Any] = {
        "competition": COMPETITION_SLUG,
        "config": config.name,
        "kernel_ref": kernel_ref,
        "notebook": config.notebook_path,
        "git_sha": get_git_sha(root),
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "status": status.get("status"),
        "status_raw": redact_credentials(json.dumps(status.get("raw", {}), default=str)),
        "download_success": (download or {}).get("success"),
        "output_dir": (download or {}).get("output_dir"),
        "metrics": None,
        "submission_generated": False,
        "leaderboard_submitted": False,
        "type1_validated": False,
    }
    # try to parse metrics from downloaded log
    if download and download.get("success"):
        out_dir = Path(download["output_dir"])
        for log in list(out_dir.glob("*.log")) + list((out_dir / "extracted").glob("*.log")):
            try:
                text = log.read_text(encoding="utf-8", errors="ignore")
                record["metrics"] = parse_metrics_from_log(text)
                break
            except Exception:
                pass
        # check for submission.csv presence (local artifact, NOT submitted)
        for sub in [out_dir / "submission.csv", out_dir / "extracted" / "submission.csv"]:
            if sub.exists():
                record["submission_generated"] = True
                record["submission_path"] = str(sub)
                break
    return record


def save_experiment_record(record: Dict[str, Any], project_root: Optional[Path] = None) -> Path:
    root = get_repo_root(project_root)
    out = root / "artifacts" / "kaggle" / record["config"] / "experiment_record.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(record, indent=2, default=str), encoding="utf-8")
    return out
