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

import base64
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import zipfile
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
# Pinned to the exact version used for Phase 18/19 local frozen validation in this repo.
LIFELINES_VERSION = "0.30.3"
LIFELINES_DEPS_DATASET = "indiancouple/novartis-bc-lifelines-deps"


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


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_frozen_feature_config(project_root: Optional[Path] = None) -> Dict[str, Any]:
    root = get_repo_root(project_root)
    frozen_src = root / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"
    if not frozen_src.exists():
        raise FileNotFoundError(f"Frozen feature JSON missing: {frozen_src}")
    data = json.loads(frozen_src.read_text(encoding="utf-8"))
    names = data.get("feature_names") if isinstance(data, dict) else None
    if (
        not isinstance(data, dict)
        or data.get("n_features") != 140
        or not isinstance(names, list)
        or len(names) != 140
        or len(set(names)) != 140
        or not all(isinstance(name, str) for name in names)
    ):
        raise ValueError("Frozen feature JSON must have n_features==140 and 140 unique string feature_names")
    return data


def build_embedded_source_archive(project_root: Optional[Path] = None) -> bytes:
    """Build a deterministic zip of required novartis_bc source files."""
    root = get_repo_root(project_root)
    src_pkg = root / "src" / "novartis_bc"
    if not src_pkg.exists():
        raise FileNotFoundError(f"Bundled source package missing: {src_pkg}")
    files = sorted(
        p for p in src_pkg.rglob("*")
        if p.is_file() and p.suffix == ".py" and "__pycache__" not in p.parts
    )
    if not files:
        raise FileNotFoundError(f"No Python source files found under: {src_pkg}")
    # Ensure frozen runner exists in the embedded source.
    pipeline = src_pkg / "pipeline.py"
    if not pipeline.exists() or "def run_frozen_candidate" not in pipeline.read_text(encoding="utf-8"):
        raise ValueError("Embedded source missing frozen runner (run_frozen_candidate)")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in files:
            arcname = path.relative_to(root / "src").as_posix()  # novartis_bc/...
            info = zipfile.ZipInfo(arcname)
            info.date_time = (2026, 1, 1, 0, 0, 0)
            info.compress_type = zipfile.ZIP_DEFLATED
            # Normalize line endings for deterministic bytes.
            text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            zf.writestr(info, text.encode("utf-8"))
    return buf.getvalue()


def _b64_lines(data: bytes, width: int = 120) -> List[str]:
    s = base64.b64encode(data).decode("ascii")
    return [s[i:i + width] for i in range(0, len(s), width)]


def render_self_contained_final_notebook(project_root: Optional[Path] = None) -> Dict[str, Any]:
    """Render a self-contained Kaggle notebook with embedded frozen JSON + source."""
    root = get_repo_root(project_root)
    frozen = load_frozen_feature_config(root)
    frozen_src = root / "docs/research/diseases/breast-cancer/novartis-progression/PHASE18_FROZEN_CANDIDATE_FEATURES.json"
    frozen_bytes = frozen_src.read_bytes()  # exact authoritative bytes for SHA-256 match
    frozen_sha = sha256_bytes(frozen_bytes)
    src_zip = build_embedded_source_archive(root)
    src_sha = sha256_bytes(src_zip)

    frozen_b64 = _b64_lines(frozen_bytes)
    src_b64 = _b64_lines(src_zip)

    bootstrap = [
        "import base64, hashlib, io, json, os, sys, zipfile\n",
        "from pathlib import Path\n",
        "\n",
        f"EXPECTED_FROZEN_SHA256 = {frozen_sha!r}\n",
        "EXPECTED_N_FEATURES = 140\n",
        "EXPECTED_MODEL = 'cox_ph'\n",
        "EXPECTED_PENALIZER = 2.0\n",
        "EXPECTED_L1_RATIO = 0.0\n",
        "EXPECTED_N_SPLITS = 5\n",
        "EXPECTED_SEED = 42\n",
        "EMBEDDED_FROZEN_JSON_B64 = (\n",
    ]
    for line in frozen_b64:
        bootstrap.append(f"    {line!r}\n")
    bootstrap += [
        ")\n",
        "EMBEDDED_SRC_ZIP_B64 = (\n",
    ]
    for line in src_b64:
        bootstrap.append(f"    {line!r}\n")
    bootstrap += [
        ")\n",
        "\n",
        f"EXPECTED_LIFELINES_VERSION = {LIFELINES_VERSION!r}\n",
        "work = Path('/kaggle/working') if Path('/kaggle/working').exists() else Path.cwd()\n",
        "work.mkdir(parents=True, exist_ok=True)\n",
        "src_dir = work / '_embedded_src'\n",
        "if src_dir.exists():\n",
        "    import shutil\n",
        "    shutil.rmtree(src_dir)\n",
        "src_dir.mkdir(parents=True, exist_ok=True)\n",
        "frozen_path = work / 'phase18_frozen_features.json'\n",
        "\n",
        "frozen_bytes = base64.b64decode(EMBEDDED_FROZEN_JSON_B64.encode('ascii'))\n",
        "actual_frozen_sha = hashlib.sha256(frozen_bytes).hexdigest()\n",
        "if actual_frozen_sha != EXPECTED_FROZEN_SHA256:\n",
        "    raise ValueError(f'Frozen JSON SHA256 mismatch: {actual_frozen_sha} != {EXPECTED_FROZEN_SHA256}')\n",
        "frozen_data = json.loads(frozen_bytes.decode('utf-8'))\n",
        "names = frozen_data.get('feature_names')\n",
        "if frozen_data.get('n_features') != EXPECTED_N_FEATURES or not isinstance(names, list) or len(names) != EXPECTED_N_FEATURES or len(set(names)) != EXPECTED_N_FEATURES:\n",
        "    raise ValueError('Frozen feature config must contain exactly 140 unique feature_names')\n",
        "if not all(isinstance(n, str) for n in names):\n",
        "    raise ValueError('Frozen feature names must be strings')\n",
        "frozen_path.write_bytes(frozen_bytes)\n",
        "\n",
        "src_zip_bytes = base64.b64decode(EMBEDDED_SRC_ZIP_B64.encode('ascii'))\n",
        "with zipfile.ZipFile(io.BytesIO(src_zip_bytes)) as zf:\n",
        "    zf.extractall(src_dir)\n",
        "if str(src_dir) not in sys.path:\n",
        "    sys.path.insert(0, str(src_dir))\n",
        "if str(work) not in sys.path:\n",
        "    sys.path.insert(0, str(work))\n",
        "\n",
        "# Offline dependency install from attached dataset/kernel source (no internet).\n",
        "dep_install = {'attempted': False, 'source': None, 'success': False, 'detail': None}\n",
        "def _pip_install_offline(find_links, pkg_spec):\n",
        "    import subprocess\n",
        "    cmd = [sys.executable, '-m', 'pip', 'install', '--no-index', '--find-links', str(find_links), pkg_spec]\n",
        "    r = subprocess.run(cmd, capture_output=True, text=True)\n",
        "    return r.returncode == 0, (r.stdout or '')[-500:], (r.stderr or '')[-500:]\n",
        "try:\n",
        "    import lifelines as _lf_pre\n",
        "    dep_install['success'] = True\n",
        "    dep_install['source'] = 'preinstalled'\n",
        "except Exception:\n",
        "    in_root = Path('/kaggle/input')\n",
        "    candidates = []\n",
        "    if in_root.exists():\n",
        "        # Preferred: explicit dataset mount containing lifelines wheel\n",
        "        for p in sorted(in_root.rglob('lifelines*.whl')):\n",
        "            candidates.append(('wheel_dir', p.parent))\n",
        "        for p in sorted(in_root.rglob('install_requirements.sh')):\n",
        "            candidates.append(('install_script', p))\n",
        "    seen = set()\n",
        "    for kind, cand in candidates:\n",
        "        key = str(cand)\n",
        "        if key in seen:\n",
        "            continue\n",
        "        seen.add(key)\n",
        "        dep_install['attempted'] = True\n",
        "        dep_install['source'] = key\n",
        "        if kind == 'wheel_dir':\n",
        "            ok, out, err = _pip_install_offline(cand, f'lifelines=={EXPECTED_LIFELINES_VERSION}')\n",
        "            dep_install['detail'] = {'stdout_tail': out, 'stderr_tail': err}\n",
        "            if ok:\n",
        "                dep_install['success'] = True\n",
        "                break\n",
        "        elif kind == 'install_script':\n",
        "            import subprocess\n",
        "            r = subprocess.run(['bash', str(cand)], capture_output=True, text=True)\n",
        "            dep_install['detail'] = {'stdout_tail': (r.stdout or '')[-500:], 'stderr_tail': (r.stderr or '')[-500:]}\n",
        "            if r.returncode == 0:\n",
        "                dep_install['success'] = True\n",
        "                break\n",
        "\n",
        "# Dynamic input discovery under /kaggle/input (no fixed mount assumption).\n",
        "input_root = Path('/kaggle/input')\n",
        "input_files = []\n",
        "if input_root.exists():\n",
        "    for p in sorted(input_root.rglob('*')):\n",
        "        if p.is_file():\n",
        "            input_files.append(str(p))\n",
        "DATA_ROOT = None\n",
        "for c in [\n",
        "    '/kaggle/input/novartis-breastcancer',\n",
        "    '/kaggle/input/competitions/novartis-breastcancer',\n",
        "    '/kaggle/input',\n",
        "    'novartis-breastcancer',\n",
        "    '../novartis-breastcancer',\n",
        "]:\n",
        "    if os.path.exists(os.path.join(c, 'train.csv')) and os.path.exists(os.path.join(c, 'test.csv')):\n",
        "        DATA_ROOT = c\n",
        "        break\n",
        "if DATA_ROOT is None and input_root.exists():\n",
        "    for p in sorted(input_root.rglob('train.csv')):\n",
        "        cand = str(p.parent)\n",
        "        if os.path.exists(os.path.join(cand, 'test.csv')):\n",
        "            DATA_ROOT = cand\n",
        "            break\n",
        "if DATA_ROOT is None:\n",
        "    raise FileNotFoundError('train.csv/test.csv not found under /kaggle/input')\n",
        "\n",
        "import importlib, platform\n",
        "required_modules = ['novartis_bc.pipeline', 'lifelines', 'pandas', 'numpy', 'sklearn']\n",
        "import_checks = {}\n",
        "for mod in required_modules:\n",
        "    importlib.import_module(mod)\n",
        "    import_checks[mod] = True\n",
        "import lifelines\n",
        "lifelines_version = getattr(lifelines, '__version__', 'unknown')\n",
        "if lifelines_version != EXPECTED_LIFELINES_VERSION:\n",
        "    raise RuntimeError(f'lifelines version mismatch: {lifelines_version} != {EXPECTED_LIFELINES_VERSION}')\n",
        "from novartis_bc.pipeline import run_frozen_candidate, EXCLUDED_FROM_PRIMARY, PRUNED_CATEGORY_PREFIXES\n",
        "\n",
        "diagnostics = {\n",
        "    'python_version': platform.python_version(),\n",
        "    'lifelines_version': lifelines_version,\n",
        "    'expected_lifelines_version': EXPECTED_LIFELINES_VERSION,\n",
        "    'cwd': os.getcwd(),\n",
        "    'data_root': DATA_ROOT,\n",
        "    'input_files_count': len(input_files),\n",
        "    'input_files_sample': input_files[:50],\n",
        "    'embedded_frozen_json_sha256': actual_frozen_sha,\n",
        "    'frozen_feature_count': len(names),\n",
        "    'frozen_feature_unique_count': len(set(names)),\n",
        "    'extracted_src_dir': str(src_dir),\n",
        "    'extracted_frozen_json_path': str(frozen_path),\n",
        "    'required_imports': import_checks,\n",
        "    'dependency_install': dep_install,\n",
        "    'model_config': {\n",
        "        'model': EXPECTED_MODEL,\n",
        "        'penalizer': EXPECTED_PENALIZER,\n",
        "        'l1_ratio': EXPECTED_L1_RATIO,\n",
        "        'n_splits': EXPECTED_N_SPLITS,\n",
        "        'seed': EXPECTED_SEED,\n",
        "        'prune_uncertain_categories': True,\n",
        "        'risk_direction': 'higher_prediction_higher_risk',\n",
        "        'type2_only': True,\n",
        "    },\n",
        "    'excluded_feature_count': len(EXCLUDED_FROM_PRIMARY),\n",
        "    'pruned_prefix_count': len(PRUNED_CATEGORY_PREFIXES),\n",
        "}\n",
        "with open(work / 'phase19_diagnostics.json', 'w', encoding='utf-8') as fh:\n",
        "    json.dump(diagnostics, fh, indent=2)\n",
        "print(json.dumps({k:v for k,v in diagnostics.items() if k != 'input_files_sample'}, indent=2))\n",
        "print('INPUT_FILES_SAMPLE=', diagnostics['input_files_sample'][:10])\n",
    ]

    run_cell = [
        "record = run_frozen_candidate(DATA_ROOT, str(work), frozen_feature_names=names)\n",
        "with open(work / 'phase19_run_record.json', 'w', encoding='utf-8') as fh:\n",
        "    json.dump(record, fh, indent=2)\n",
        "print(json.dumps({k: v for k, v in record.items() if k != 'fold_scores'}, indent=2))\n",
        "print('fold_scores=', record['fold_scores'])\n",
    ]

    nb = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    "# Novartis Breast Cancer - Final (self-contained frozen pipeline)\n",
                    "\n",
                    "Self-contained Kaggle execution notebook. Embeds the authoritative frozen feature config and required `novartis_bc` source archive, extracts them into `/kaggle/working`, verifies SHA-256/count, then runs the frozen Cox candidate only. No competition submission is performed.\n",
                ],
            },
            {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": bootstrap},
            {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": run_cell},
        ],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.10"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    return {
        "notebook": nb,
        "frozen_sha256": frozen_sha,
        "source_archive_sha256": src_sha,
        "n_features": len(frozen["feature_names"]),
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
        frozen_data = load_frozen_feature_config(root)
    except Exception as e:
        return {"success": False, "error": f"Frozen feature JSON is invalid: {e}"}

    if output_dir is None:
        output_dir = root / "artifacts" / "kaggle" / config.name
    output_dir.mkdir(parents=True, exist_ok=True)

    notebook_out = output_dir / config.code_file
    rendered = None
    if config.name == "final":
        try:
            rendered = render_self_contained_final_notebook(root)
        except Exception as e:
            return {"success": False, "error": f"Failed to render self-contained notebook: {e}"}
        notebook_out.write_text(json.dumps(rendered["notebook"], indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    else:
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

    dataset_sources = [LIFELINES_DEPS_DATASET] if config.name == "final" else []
    meta_path = create_kernel_metadata(
        output_dir=output_dir,
        title=config.title,
        slug=config.kernel_slug,
        username=username,
        code_file=config.code_file,
        enable_gpu=False,
        enable_internet=False,
        is_private=True,
        dataset_sources=dataset_sources,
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
        "dataset_sources": meta.get("dataset_sources", []),
        "internet_enabled": meta["enable_internet"],
        "bundled_source": str(dst_pkg),
        "frozen_features_path": str(frozen_out),
        "frozen_features_sha256": (rendered or {}).get("frozen_sha256") or sha256_bytes(frozen_src.read_bytes()),
        "embedded_source_archive_sha256": (rendered or {}).get("source_archive_sha256"),
        "self_contained": config.name == "final",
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
