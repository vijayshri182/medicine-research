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

## Authentication setup
Provide credentials via one of (never commit):
1. `KAGGLE_API_TOKEN` environment variable (preferred)
2. project `.env` containing `KAGGLE_API_TOKEN=...` (gitignored)
3. `~/.kaggle/access_token`
4. `~/.kaggle/kaggle.json` (legacy; also provides username)

Verify:
```powershell
python scripts/kaggle_novartis.py verify-auth
```

## Competition access verification (read-only)
```powershell
python scripts/kaggle_novartis.py verify-access
```
Uses `kaggle competitions files -c novartis-breast-cancer-progression-prediction-challenge` (read-only, no submission).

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
