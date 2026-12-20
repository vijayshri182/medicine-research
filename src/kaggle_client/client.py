r"""Generic Kaggle CLI automation.

Adapted from the proven implementation in:
  C:\Users\ABCOM\IndianCoupleComedy\app\character_generation\kaggle.py
(verified end-to-end; see IndianCoupleComedy docs/content_intelligence/KAGGLE_INTEGRATION_VERIFICATION.md)

Generic only: no character-generation or competition-specific logic.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional

KAGGLE_CLI = shutil.which("kaggle")


class KaggleError(Exception):
    pass


class KaggleAuthError(KaggleError):
    pass


class KaggleSubmissionBlockedError(KaggleError):
    """Raised when a blocked competition submission command is attempted."""


# ---------------------------------------------------------------------------
# Credential loading
# ---------------------------------------------------------------------------

def _load_dotenv(path: Path) -> Dict[str, str]:
    env: Dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" in line:
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            if key:
                env[key] = val
    return env


def load_kaggle_token(project_root: Optional[Path] = None) -> Optional[str]:
    """Load KAGGLE_API_TOKEN from env/.env/~/.kaggle. Never prints the token."""
    existing = os.environ.get("KAGGLE_API_TOKEN", "").strip()
    if existing:
        return existing

    if project_root is None:
        project_root = Path(__file__).resolve().parents[2]
    env_vars = _load_dotenv(project_root / ".env")
    token = env_vars.get("KAGGLE_API_TOKEN", "").strip()
    if token:
        return token

    token_file = Path.home() / ".kaggle" / "access_token"
    if token_file.exists():
        try:
            val = token_file.read_text(encoding="utf-8").strip()
            if val:
                return val
        except Exception:
            pass

    json_file = Path.home() / ".kaggle" / "kaggle.json"
    if json_file.exists():
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
            key = data.get("key", "")
            if key:
                return key
        except Exception:
            pass
    return None


def get_token_source(project_root: Optional[Path] = None) -> str:
    existing = os.environ.get("KAGGLE_API_TOKEN", "").strip()
    if existing:
        return "environment variable"
    if project_root is None:
        project_root = Path(__file__).resolve().parents[2]
    env_vars = _load_dotenv(project_root / ".env")
    if env_vars.get("KAGGLE_API_TOKEN", "").strip():
        return "project .env"
    token_file = Path.home() / ".kaggle" / "access_token"
    if token_file.exists() and token_file.read_text(encoding="utf-8").strip():
        return "Kaggle credentials file (access_token)"
    json_file = Path.home() / ".kaggle" / "kaggle.json"
    if json_file.exists():
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
            if data.get("key"):
                return "Kaggle credentials file (kaggle.json)"
        except Exception:
            pass
    return "none"


def _get_kaggle_env(project_root: Optional[Path] = None) -> Dict[str, str]:
    env = dict(os.environ)
    token = load_kaggle_token(project_root)
    if token and not env.get("KAGGLE_API_TOKEN"):
        env["KAGGLE_API_TOKEN"] = token
    return env


def discover_kaggle_username(project_root: Optional[Path] = None) -> Optional[str]:
    json_file = Path.home() / ".kaggle" / "kaggle.json"
    if json_file.exists():
        try:
            data = json.loads(json_file.read_text(encoding="utf-8"))
            username = data.get("username", "")
            if username:
                return username
        except Exception:
            pass
    result = run_kaggle_command(["config", "view"], project_root=project_root, timeout=15)
    if result["success"]:
        for line in result["stdout"].splitlines():
            if "username" in line.lower() and ":" in line:
                val = line.split(":", 1)[-1].strip()
                if val and val.lower() not in ("none", "null", ""):
                    return val
    return None


# ---------------------------------------------------------------------------
# CLI checks
# ---------------------------------------------------------------------------

def _kaggle_cli_cmd() -> List[str]:
    if KAGGLE_CLI:
        return [KAGGLE_CLI]
    return [sys.executable, "-m", "kaggle"]


def check_kaggle_installed() -> bool:
    """Return True only when a Kaggle CLI probe actually succeeds.

    A failed probe (for example ``No module named kaggle`` on stderr, or
    ``'kaggle' is not recognized`` on Windows) must NOT count as an
    installation. The previous implementation matched the literal word
    "kaggle" anywhere in stdout+stderr, producing false positives when the
    CLI was missing. Success requires exit code 0 and a version line
    containing "kaggle" on stdout.
    """
    for cmd in (
        [KAGGLE_CLI or "kaggle", "--version"],
        [sys.executable, "-m", "kaggle", "--version"],
    ):
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        except (FileNotFoundError, subprocess.TimeoutExpired):
            continue
        if result.returncode != 0:
            continue
        stdout = (result.stdout or "").strip()
        if re.search(r"\bkaggle\b", stdout, flags=re.IGNORECASE):
            return True
    return False


def check_kaggle_auth(project_root: Optional[Path] = None) -> bool:
    return load_kaggle_token(project_root) is not None


def get_kaggle_version() -> Optional[str]:
    """Return the installed CLI version string, or None if no CLI runs."""
    for cmd in (
        [KAGGLE_CLI or "kaggle", "--version"],
        [sys.executable, "-m", "kaggle", "--version"],
    ):
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
        except Exception:
            continue
        if result.returncode != 0:
            continue
        stdout = (result.stdout or "").strip()
        if stdout and re.search(r"\bkaggle\b", stdout, flags=re.IGNORECASE):
            return stdout.splitlines()[0].strip()
    return None


# ---------------------------------------------------------------------------
# Credential redaction
# ---------------------------------------------------------------------------

def redact_credentials(text: str) -> str:
    if not text:
        return text
    text = re.sub(r'KGAT_[a-zA-Z0-9_-]{10,}', '[REDACTED]', text)
    text = re.sub(r'kaggle_[a-zA-Z0-9]{10,}', '[REDACTED]', text)
    text = re.sub(r'hf_[a-zA-Z0-9]{10,}', '[REDACTED]', text)
    text = re.sub(r'"key":\s*"[^"]+"', '"key": "[REDACTED]"', text)
    text = re.sub(r'"username":\s*"[^"]+"', '"username": "[REDACTED]"', text)
    text = re.sub(r'"token":\s*"[^"]+"', '"token": "[REDACTED]"', text)
    return text


# ---------------------------------------------------------------------------
# Safety guard
# ---------------------------------------------------------------------------

_BLOCKED_SUBCOMMANDS = [
    ("competitions", "submit"),
    ("c", "submit"),
    ("competitions", "submissions"),  # avoid accidental submission-related mutations; list is read-only but keep conservative? no, listing is fine
]

# Allow listing submissions? better block only submit. 
_BLOCKED_SUBCOMMANDS = [
    ("competitions", "submit"),
    ("c", "submit"),
]


def _is_blocked_command(args: List[str]) -> bool:
    lowered = [str(a).lower() for a in args]
    for i in range(len(lowered) - 1):
        pair = (lowered[i], lowered[i + 1])
        if pair in _BLOCKED_SUBCOMMANDS:
            return True
    return False


def assert_not_competition_submission(args: List[str]) -> None:
    if _is_blocked_command(args):
        raise KaggleSubmissionBlockedError(
            "Blocked: competition submission commands are not allowed by policy."
        )


# ---------------------------------------------------------------------------
# Command execution
# ---------------------------------------------------------------------------

def run_kaggle_command(
    args: List[str],
    project_root: Optional[Path] = None,
    timeout: int = 300,
) -> Dict[str, Any]:
    """Run a Kaggle CLI command with secure credential handling and submission guard."""
    assert_not_competition_submission(args)
    if not check_kaggle_installed():
        return {
            "returncode": -1,
            "stdout": "",
            "stderr": "Kaggle CLI not installed. Install with: pip install kaggle",
            "success": False,
        }
    if not check_kaggle_auth(project_root):
        return {
            "returncode": -1,
            "stdout": "",
            "stderr": "Kaggle credentials not configured. Set KAGGLE_API_TOKEN in .env or environment.",
            "success": False,
        }
    env = _get_kaggle_env(project_root)
    cli_cmd = _kaggle_cli_cmd()
    try:
        result = subprocess.run(
            cli_cmd + args,
            capture_output=True, text=True, timeout=timeout, env=env,
        )
        stdout = redact_credentials(result.stdout)
        stderr = redact_credentials(result.stderr)
        return {
            "returncode": result.returncode,
            "stdout": stdout,
            "stderr": stderr,
            "success": result.returncode == 0,
        }
    except subprocess.TimeoutExpired:
        return {"returncode": -1, "stdout": "", "stderr": "Command timed out", "success": False}
    except Exception as e:
        return {"returncode": -1, "stdout": "", "stderr": redact_credentials(str(e)), "success": False}


# ---------------------------------------------------------------------------
# Kernel / notebook operations
# ---------------------------------------------------------------------------

def create_kernel_metadata(
    output_dir: Path,
    title: str,
    slug: str,
    username: str,
    code_file: str,
    enable_gpu: bool = False,
    enable_internet: bool = False,
    is_private: bool = True,
    dataset_sources: Optional[List[str]] = None,
    competition_sources: Optional[List[str]] = None,
    kernel_sources: Optional[List[str]] = None,
    language: str = "python",
) -> Path:
    if not username or not username.strip():
        raise KaggleError("Username is required for kernel metadata")
    metadata = {
        "id": f"{username}/{slug}",
        "title": title,
        "code_file": code_file,
        "language": language,
        "kernel_type": "notebook",
        "is_private": is_private,
        "enable_gpu": enable_gpu,
        "enable_tpu": False,
        "enable_internet": enable_internet,
        "dataset_sources": dataset_sources or [],
        "competition_sources": competition_sources or [],
        "kernel_sources": kernel_sources or [],
    }
    path = output_dir / "kernel-metadata.json"
    path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return path


def prepare_notebook(
    template_path: Path,
    output_path: Path,
    replacements: Optional[Dict[str, str]] = None,
) -> Path:
    if not template_path.exists():
        raise KaggleError(f"Template not found: {template_path}")
    content = template_path.read_text(encoding="utf-8")
    if replacements:
        for key, value in replacements.items():
            content = content.replace(key, value)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")
    return output_path


def submit_notebook(
    notebook_dir: Path,
    project_root: Optional[Path] = None,
    timeout: int = 120,
) -> Dict[str, Any]:
    """Push a notebook kernel (NOT a competition submission)."""
    if not (notebook_dir / "kernel-metadata.json").exists():
        return {"success": False, "error": "kernel-metadata.json not found in directory"}
    try:
        meta = json.loads((notebook_dir / "kernel-metadata.json").read_text(encoding="utf-8"))
        if not meta.get("id") or "/" not in meta["id"]:
            return {"success": False, "error": "Invalid kernel metadata: missing or invalid id (username/slug)"}
    except json.JSONDecodeError:
        return {"success": False, "error": "Invalid kernel-metadata.json"}
    return run_kaggle_command(
        ["kernels", "push", "-p", str(notebook_dir)],
        project_root=project_root, timeout=timeout,
    )


def check_kernel_status(kernel_ref: str, project_root: Optional[Path] = None) -> Dict[str, Any]:
    result = run_kaggle_command(
        ["kernels", "status", kernel_ref],
        project_root=project_root, timeout=30,
    )
    status = "unknown"
    if result["success"]:
        output = (result["stdout"] + result["stderr"]).lower()
        if "complete" in output or "success" in output:
            status = "complete"
        elif "running" in output or "queued" in output or "pending" in output:
            status = "running"
        elif "error" in output or "fail" in output:
            status = "failed"
    else:
        err = (result["stderr"] + result["stdout"]).lower()
        if "not found" in err or "404" in err:
            status = "not_found"
        elif "error" in err or "fail" in err:
            status = "failed"
        elif "timeout" in err:
            status = "timeout"
    return {"status": status, "raw": result}


def poll_kernel_status(
    kernel_ref: str,
    project_root: Optional[Path] = None,
    interval_sec: int = 30,
    max_duration_sec: int = 3600,
) -> Dict[str, Any]:
    start = time.time()
    last_status = "unknown"
    while time.time() - start < max_duration_sec:
        result = check_kernel_status(kernel_ref, project_root)
        last_status = result["status"]
        if last_status in ("complete", "failed", "not_found", "timeout"):
            return result
        time.sleep(interval_sec)
    return {"status": "timeout", "raw": {"stderr": "Polling timed out"}}


def get_kernel_output(
    kernel_ref: str,
    output_dir: Path,
    project_root: Optional[Path] = None,
    timeout: int = 300,
) -> Dict[str, Any]:
    output_dir.mkdir(parents=True, exist_ok=True)
    return run_kaggle_command(
        ["kernels", "output", kernel_ref, "-p", str(output_dir)],
        project_root=project_root, timeout=timeout,
    )


# ---------------------------------------------------------------------------
# Safe ZIP extraction
# ---------------------------------------------------------------------------

def safe_extract_zip(
    zip_path: Path,
    extract_dir: Path,
    expected_files: Optional[List[str]] = None,
    overwrite: bool = False,
) -> Dict[str, Any]:
    if not zip_path.exists():
        return {"success": False, "error": f"ZIP not found: {zip_path}", "extracted": [], "missing": [], "skipped": []}

    extract_dir = extract_dir.resolve()
    extract_dir.mkdir(parents=True, exist_ok=True)

    extracted: List[str] = []
    skipped: List[str] = []
    errors: List[str] = []
    missing = list(expected_files) if expected_files else []

    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            for member in zf.namelist():
                if os.path.isabs(member):
                    errors.append(f"Rejected absolute path: {member}")
                    continue
                parts = member.replace("\\", "/").split("/")
                if ".." in parts:
                    errors.append(f"Rejected path traversal: {member}")
                    continue
                target = (extract_dir / member).resolve()
                try:
                    target.relative_to(extract_dir)
                except ValueError:
                    errors.append(f"Rejected path outside extract dir: {member}")
                    continue
                if member.endswith("/"):
                    target.mkdir(parents=True, exist_ok=True)
                    continue
                if target.is_symlink():
                    errors.append(f"Rejected symlink target: {member}")
                    continue
                if target.exists() and not overwrite:
                    skipped.append(member)
                    if member in missing:
                        missing.remove(member)
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(member) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                extracted.append(member)
                if member in missing:
                    missing.remove(member)

            if expected_files:
                for ef in expected_files:
                    if ef not in extracted and ef not in skipped and not (extract_dir / ef).exists():
                        if ef not in missing:
                            missing.append(ef)

        return {
            "success": len(errors) == 0,
            "extracted": extracted,
            "skipped": skipped,
            "missing": missing,
            "errors": errors,
            "count": len(extracted),
        }
    except zipfile.BadZipFile:
        return {"success": False, "error": "Invalid ZIP file", "extracted": [], "skipped": [], "missing": missing if expected_files else []}
    except Exception as e:
        return {"success": False, "error": str(e), "extracted": [], "skipped": [], "missing": missing if expected_files else []}
