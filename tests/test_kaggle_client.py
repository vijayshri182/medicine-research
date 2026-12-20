import json
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch

import pytest

from kaggle_client.client import (
    KaggleSubmissionBlockedError,
    _load_dotenv,
    assert_not_competition_submission,
    check_kaggle_installed,
    check_kernel_status,
    create_kernel_metadata,
    discover_kaggle_username,
    get_kernel_output,
    get_kaggle_version,
    load_kaggle_token,
    redact_credentials,
    run_kaggle_command,
    safe_extract_zip,
    submit_notebook,
)


def test_dotenv_loads_and_strips():
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / ".env"
        p.write_text('# c\nKAGGLE_API_TOKEN="abc"\n', encoding="utf-8")
        env = _load_dotenv(p)
        assert env["KAGGLE_API_TOKEN"] == "abc"


def test_load_token_env_precedence(monkeypatch):
    monkeypatch.setenv("KAGGLE_API_TOKEN", "envtok")
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / ".env").write_text("KAGGLE_API_TOKEN=dotenv\n", encoding="utf-8")
        assert load_kaggle_token(Path(td)) == "envtok"


def test_load_token_from_dotenv(monkeypatch):
    monkeypatch.delenv("KAGGLE_API_TOKEN", raising=False)
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / ".env").write_text("KAGGLE_API_TOKEN=dotenv\n", encoding="utf-8")
        # also ensure no ~/.kaggle interference by pointing home? easier: just assert dotenv works when env missing
        tok = load_kaggle_token(Path(td))
        assert tok == "dotenv"


def test_load_token_missing(monkeypatch):
    monkeypatch.delenv("KAGGLE_API_TOKEN", raising=False)
    with tempfile.TemporaryDirectory() as td:
        # no .env, and may fall back to home files; force home to empty
        monkeypatch.setattr(Path, "home", lambda: Path(td) / "home")
        assert load_kaggle_token(Path(td)) is None


def test_redact_credentials():
    text = '{"username":"u","key":"kaggle_abcdefghijklmnopqrstuvwxyz","token":"KGAT_abcdefghijklmnopqrstuvwxyz"}'
    red = redact_credentials(text)
    assert "abcdefghijklmnopqrstuvwxyz" not in red
    assert "[REDACTED]" in red


def test_submission_blocked():
    with pytest.raises(KaggleSubmissionBlockedError):
        assert_not_competition_submission(["competitions", "submit", "-c", "foo"])
    with pytest.raises(KaggleSubmissionBlockedError):
        assert_not_competition_submission(["c", "submit"])
    # non-submit is allowed
    assert_not_competition_submission(["competitions", "files", "-c", "foo"]) is None


def test_run_kaggle_command_blocks_submission(monkeypatch):
    # should block before checking install/auth
    with pytest.raises(KaggleSubmissionBlockedError):
        run_kaggle_command(["competitions", "submit", "-c", "x"])


def test_run_kaggle_command_auth_failure(monkeypatch):
    monkeypatch.setattr("kaggle_client.client.check_kaggle_installed", lambda: True)
    monkeypatch.setattr("kaggle_client.client.check_kaggle_auth", lambda project_root=None: False)
    r = run_kaggle_command(["kernels", "list", "--mine"])
    assert r["success"] is False
    assert "credentials" in r["stderr"].lower()


def test_run_kaggle_command_success(monkeypatch):
    monkeypatch.setattr("kaggle_client.client.check_kaggle_installed", lambda: True)
    monkeypatch.setattr("kaggle_client.client.check_kaggle_auth", lambda project_root=None: True)
    monkeypatch.setattr("kaggle_client.client._get_kaggle_env", lambda project_root=None: {})

    class R:
        returncode = 0
        stdout = "ok"
        stderr = ""

    monkeypatch.setattr("subprocess.run", lambda *a, **k: R())
    r = run_kaggle_command(["kernels", "list"])
    assert r["success"] is True
    assert r["stdout"] == "ok"


def test_check_kaggle_installed_rejects_missing_module_error(monkeypatch):
    """A failed probe containing the word 'kaggle' must not count as installed."""
    monkeypatch.setattr("kaggle_client.client.KAGGLE_CLI", None)

    def fake_run(cmd, **kwargs):
        return subprocess.CompletedProcess(
            cmd,
            1,
            "",
            "Traceback ...\nModuleNotFoundError: No module named 'kaggle'\n",
        )

    monkeypatch.setattr("kaggle_client.client.subprocess.run", fake_run)
    assert check_kaggle_installed() is False
    assert get_kaggle_version() is None


def test_check_kaggle_installed_accepts_successful_version_probe(monkeypatch):
    monkeypatch.setattr("kaggle_client.client.KAGGLE_CLI", None)

    def fake_run(cmd, **kwargs):
        return subprocess.CompletedProcess(cmd, 0, "kaggle 1.8.0\n", "")

    monkeypatch.setattr("kaggle_client.client.subprocess.run", fake_run)
    assert check_kaggle_installed() is True
    assert get_kaggle_version() == "kaggle 1.8.0"


def test_check_kaggle_installed_falls_back_to_python_module(monkeypatch):
    monkeypatch.setattr("kaggle_client.client.KAGGLE_CLI", None)
    calls = []

    def fake_run(cmd, **kwargs):
        calls.append(cmd)
        if cmd[0] == "kaggle":
            raise FileNotFoundError("kaggle is not on PATH")
        return subprocess.CompletedProcess(cmd, 0, "kaggle 1.8.1\n", "")

    monkeypatch.setattr("kaggle_client.client.subprocess.run", fake_run)
    assert check_kaggle_installed() is True
    assert len(calls) == 2
    assert calls[0] == ["kaggle", "--version"]
    assert calls[1][1:3] == ["-m", "kaggle"]


def test_create_kernel_metadata():
    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        p = create_kernel_metadata(out, "T", "slug", "user", code_file="nb.ipynb", enable_internet=False, competition_sources=["comp"])
        meta = json.loads(p.read_text())
        assert meta["id"] == "user/slug"
        assert meta["enable_internet"] is False
        assert meta["competition_sources"] == ["comp"]


def test_create_kernel_metadata_requires_username():
    with tempfile.TemporaryDirectory() as td:
        with pytest.raises(Exception):
            create_kernel_metadata(Path(td), "T", "slug", "", code_file="nb.ipynb")


def test_submit_notebook_missing_metadata():
    with tempfile.TemporaryDirectory() as td:
        r = submit_notebook(Path(td))
        assert r["success"] is False


def test_submit_notebook_success(monkeypatch):
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        (d / "kernel-metadata.json").write_text(json.dumps({"id": "user/slug"}))
        monkeypatch.setattr("kaggle_client.client.run_kaggle_command", lambda *a, **k: {"success": True, "stdout": "pushed", "stderr": "", "returncode": 0})
        r = submit_notebook(d)
        assert r["success"] is True


def test_check_kernel_status_complete(monkeypatch):
    monkeypatch.setattr("kaggle_client.client.run_kaggle_command", lambda *a, **k: {"success": True, "stdout": "complete", "stderr": "", "returncode": 0})
    assert check_kernel_status("u/s")["status"] == "complete"


def test_check_kernel_status_failed(monkeypatch):
    monkeypatch.setattr("kaggle_client.client.run_kaggle_command", lambda *a, **k: {"success": False, "stdout": "", "stderr": "error", "returncode": 1})
    assert check_kernel_status("u/s")["status"] == "failed"


def test_get_kernel_output(monkeypatch):
    monkeypatch.setattr("kaggle_client.client.run_kaggle_command", lambda *a, **k: {"success": True, "stdout": "ok", "stderr": "", "returncode": 0})
    with tempfile.TemporaryDirectory() as td:
        r = get_kernel_output("u/s", Path(td))
        assert r["success"] is True


def test_safe_extract_zip_rejects_traversal():
    import zipfile
    with tempfile.TemporaryDirectory() as td:
        zp = Path(td) / "t.zip"
        with zipfile.ZipFile(zp, "w") as z:
            z.writestr("../../evil.txt", "x")
        r = safe_extract_zip(zp, Path(td) / "out")
        assert r["success"] is False or r["errors"]


def test_safe_extract_zip_skips_existing():
    import zipfile
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "out"
        out.mkdir()
        (out / "a.txt").write_text("old")
        zp = Path(td) / "t.zip"
        with zipfile.ZipFile(zp, "w") as z:
            z.writestr("a.txt", "new")
        r = safe_extract_zip(zp, out, overwrite=False)
        assert (out / "a.txt").read_text() == "old"
        assert "a.txt" in r["skipped"]


def test_discover_username_from_json(monkeypatch):
    with tempfile.TemporaryDirectory() as td:
        home = Path(td)
        kag = home / ".kaggle"
        kag.mkdir()
        (kag / "kaggle.json").write_text(json.dumps({"username": "myuser", "key": "x"}))
        monkeypatch.setattr(Path, "home", lambda: home)
        # also make sure run_kaggle_command not needed
        assert discover_kaggle_username(Path(td)) == "myuser"
