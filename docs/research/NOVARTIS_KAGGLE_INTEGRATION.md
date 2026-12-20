# Novartis Kaggle Integration (Research Execution)

## Purpose
Run Novartis breast cancer progression research notebooks on Kaggle and retrieve artifacts. This is **research execution only**. It does **not** submit to the competition leaderboard.

## Reused components (source)
Adapted from the proven IndianCoupleComedy implementation (read-only source, not modified):
- `C:\Users\ABCOM\IndianCoupleComedy\app\character_generation\kaggle.py` -> `src/kaggle_client/client.py` (generic client)
- `C:\Users\ABCOM\IndianCoupleComedy\scripts/generate_character.py` -> `scripts/kaggle_novartis.py` (workflow CLI shape)
- `C:\Users\ABCOM\IndianCoupleComedy\tests/character_generation/test_kaggle.py` + `test_kaggle_preflight.py` -> `tests/test_kaggle_client.py` (mocked tests)
- Verification reference: `C:\Users\ABCOM\IndianCoupleComedy\docs/content_intelligence/KAGGLE_INTEGRATION_VERIFICATION.md`

## Architecture
- `src/kaggle_client/client.py` — generic Kaggle CLI wrapper: credential loading, redaction, command execution, kernel metadata/push/status/poll/output, safe ZIP extraction. Blocks `competitions submit` / `c submit`.
- `src/novartis_bc/kaggle_workflow.py` — competition-specific workflow: notebook configs, packaging, auth/access verification, run/download orchestration, experiment record (includes git SHA), best-effort metric parsing.
- `scripts/kaggle_novartis.py` — CLI entrypoint.
- `notebooks/kaggle_baseline.ipynb`, `notebooks/kaggle_final.ipynb` — existing research notebooks (offline-compatible, internet disabled in kernel metadata).

## Safety / boundaries
- **No leaderboard submission.** `kaggle competitions submit` is blocked by the client guard. Generating local `submission.csv` is not submission.
- No Kaggle tokens/credentials/cookies/private keys committed or printed. Token value never displayed.
- No patient-level competition data committed. `novartis-breastcancer/` and `artifacts/` are gitignored.
- Competition execution is offline-compatible (`enable_internet=false`).
- Preserves competition metric and type-2-only validation labels. Type-1 generalization is not validated.

## Runtime requirements and installation
- The existing integration calls the official `kaggle` CLI package (`kaggle ...`, with `python -m kaggle ...` fallback). It does **not** need `kagglehub`, `python-dotenv`, or a second client implementation.
- Local CLI control requires **Python 3.11+** (current Kaggle CLI) and **`kaggle>=1.8.0`** (current API-token support). This is declared in `requirements.txt`.
- Recommended isolated Windows install in PowerShell (replace `py -3.11` with the installed 3.11+ launcher, e.g. `py -3.12`):
  ```powershell
  py -3.11 -m pip install --user pipx
  py -3.11 -m pipx ensurepath
  py -3.11 -m pipx install "kaggle>=1.8.0"
  ```
  Reopen the terminal so the pipx shims are on `PATH`. If you prefer the active project environment instead:
  ```powershell
  python -m pip install "kaggle>=1.8.0"
  ```
- The offline Kaggle notebook uses the ML dependencies in `requirements.txt`; the CLI package is needed only for local orchestration.
- A missing CLI often prints `No module named kaggle`. That is **not** an installation; `check_kaggle_installed()` now requires a zero exit code and a successful version line.

## Authentication setup (current token mechanism)
The existing loader supports a current `KGAT_...` API access token from these sources:
1. `KAGGLE_API_TOKEN` environment variable (preferred for automation)
2. project `.env` containing `KAGGLE_API_TOKEN=...` (gitignored)
3. `~/.kaggle/access_token` (raw token file)
4. `~/.kaggle/kaggle.json` (legacy username/key; also supplies username discovery)

It does not auto-detect an OAuth-only browser login as a token source, and `KAGGLE_USERNAME`/`KAGGLE_KEY` are not recognized by `verify-auth` as configured credentials (the underlying CLI may still accept them if already set locally). For reliable checks use `KAGGLE_API_TOKEN` or `~/.kaggle/access_token`; if no legacy `kaggle.json`/CLI config username is available, pass `--username` explicitly to `package`/`push`.

### Secure Windows PowerShell setup (performed locally by the user)
Never paste tokens into chat, issues, logs, notebooks, or tracked files. Do not commit them; project `.env` is gitignored and the credential files below live outside the repository.

User environment variable (preferred):
```powershell
$token = Read-Host -AsSecureString "Paste Kaggle API token"
$plain = [System.Net.NetworkCredential]::new('', $token).Password
[Environment]::SetEnvironmentVariable("KAGGLE_API_TOKEN", $plain, "User")
Remove-Variable plain, token
```
Open a new PowerShell terminal afterwards so the new user variable is inherited.

Or raw token file with user-only ACL:
```powershell
$kaggleDir = Join-Path $env:USERPROFILE ".kaggle"
New-Item -ItemType Directory -Force -Path $kaggleDir | Out-Null
$tokenPath = Join-Path $kaggleDir "access_token"
$token = Read-Host -AsSecureString "Paste Kaggle API token"
$plain = [System.Net.NetworkCredential]::new('', $token).Password
[System.IO.File]::WriteAllText($tokenPath, $plain)
$acl = Get-Acl $tokenPath
$user = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$rule = New-Object System.Security.AccessControl.FileSystemAccessRule($user, "FullControl", "Allow")
$acl.SetAccessRuleProtection($true, $false)
$acl.SetAccessRule($rule)
Set-Acl $tokenPath $acl
Remove-Variable plain, token
```

## Separate checks (run in order)
```powershell
python scripts/kaggle_novartis.py verify-cli
python scripts/kaggle_novartis.py verify-auth
python scripts/kaggle_novartis.py verify-access
```
- `verify-cli` is credential-free: `installed=true` plus a version means the CLI probe succeeded; otherwise follow the install hint above.
- `verify-auth` reports token source/username and never displays the token value. It still includes `installed` for compatibility, but use `verify-cli` as the authoritative CLI-installation check.
- `verify-access` is a read-only competition check using `kaggle competitions files -c novartis-breast-cancer-progression-prediction-challenge`; it does not submit. `success=true` requires both CLI and accepted credentials/competition access.

Do not proceed to package/push if any check fails. During this remediation, no leaderboard submission is performed.

## Package notebooks
```powershell
python scripts/kaggle_novartis.py package --notebook baseline --username <kaggle_username>
python scripts/kaggle_novartis.py package --notebook final --username <kaggle_username>
```
Creates `artifacts/kaggle/<name>/` with `notebook.ipynb` and `kernel-metadata.json` (private, internet disabled, competition source attached).

## Push (research kernel run, NOT competition submission)
```powershell
python scripts/kaggle_novartis.py push --notebook baseline --username <kaggle_username>
python scripts/kaggle_novartis.py push --notebook final --username <kaggle_username>
```

## Status / wait / download
```powershell
python scripts/kaggle_novartis.py status --kernel-ref <username/novartis-bc-baseline>
python scripts/kaggle_novartis.py wait --kernel-ref <username/novartis-bc-baseline> --interval 30 --max-wait 3600
python scripts/kaggle_novartis.py download --kernel-ref <username/novartis-bc-baseline> --notebook baseline
```
Download also writes `artifacts/kaggle/<name>/experiment_record.json` (git SHA, status, metrics parse, `leaderboard_submitted=false`).

## Artifact locations (local, gitignored)
- `artifacts/kaggle/baseline/` - packaged notebook, metadata, outputs, experiment record
- `artifacts/kaggle/final/` - same for final

## Failure recovery
- Auth failure: confirm token source with `verify-auth`; ensure token is valid; do not paste tokens into logs.
- Push failure: inspect redacted stderr; confirm username/slug and kernel metadata; retry `push`.
- Kernel error: check Kaggle kernel logs in UI; download outputs/logs; fix notebook; bump by re-push.
- Download failure: retry `download`; check kernel status first.
- If execution is partial, keep local artifacts and record; do not guess results.

## Research execution vs competition submission
- **Allowed by this workflow:** package/push/run kernel, monitor status, download outputs, collect CV metrics/OOF/submission.csv artifact.
- **Not allowed / not performed:** `kaggle competitions submit`, any leaderboard upload, any submission attempt consumption. Any future submission requires explicit user approval and a separate deliberate action outside this workflow.
