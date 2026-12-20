## Project
- Name: Medicine Research
- Root path: C:\Vijay_GitHub\medicine-research
- Primary repo/branch: medicine-research / main
- Objective: Novartis breast cancer progression research module + Kaggle pipeline (no clinical use).

## Boundaries
- `novartis-breastcancer/` git-ignored; no patient-level/derived data committed. No secrets committed.
- No Kaggle leaderboard submission / no submission attempts without explicit approval.

## Durable Decisions
- main only. Code in `src/novartis_bc/`; docs in `research/diseases/breast-cancer/novartis-progression/` and `docs/research/`.
- Official metric: `0.5*C(STUDYTYPE=1)+0.5*C(STUDYTYPE=2)`; requires both domains. Type-2-only labeled separately.
- Higher prediction = higher risk. Survival models primary (Cox/RSF/GBSA). Regression surrogates experimental only.
- Day-99 cutoff for feature engineering. Unverified count columns excluded.

## Completed Work (cumulative)
- Phase 0-8 research pipeline implemented and remediated through `3f32c2c`.
- Final remediation: fold-contained cat maps in notebooks, metric hardening, feature parity/static tests. 60 tests passed at `3f32c2c`.
- Kaggle integration added (reused IndianCoupleComedy proven pattern): generic `src/kaggle_client/client.py`, competition workflow `src/novartis_bc/kaggle_workflow.py`, CLI `scripts/kaggle_novartis.py`, docs, mocked tests.
- Local-first execution added: shared `src/novartis_bc/pipeline.py` (source of truth), `scripts/run_local_experiment.py`, experiment records (git SHA/seed/folds/metrics/artifacts). Notebooks are thin wrappers importing shared pipeline; packaging bundles `src/novartis_bc`.

## Verification (this session)
- Tests: `python -m pytest -q` -> 89 passed (includes kaggle client/workflow, notebook static, local pipeline smoke).
- Kaggle auth verification executed (preflight): installed=true, authenticated=false, token_source=none. Competition access NOT verified (no auth). No kernel execution/submission.
- Local experiment actually executed: `scripts/run_local_experiment.py --mode baseline --n-splits 5` on real data (`novartis-breastcancer/`). Cox PH selected; type-2-only CV C-index mean=0.5776 std=0.0250 (folds: 0.5841,0.6116,0.5455,0.5943,0.5525), 287 features, 30.9s, submission validated. HGB surrogate experimental mean=0.5558 (not selected). No leaderboard submission.
- Notebook packaging/kernel identification verified locally; packaged kernel bundles `src/novartis_bc` (shared pipeline).

## Known Defects / Blockers
- Kaggle credentials/CLI not configured in this environment; user must install `kaggle>=1.8.0` and set `KAGGLE_API_TOKEN` or `~/.kaggle/access_token` (legacy `~/.kaggle/kaggle.json` also supported) locally. Never paste secrets in chat.
- Kaggle execution/model validation pending (WBS-9). Type-1 generalization not validated.

## Latest Session Handoff
- Date: 2026-12-21
- Changed: Phase 18 final scientific validation/freeze/release readiness executed after Phase 10.1-17. Found root causes: (1) Phase 9 report fold list was a transcription error; authoritative JSON (`artifacts/local/phase9/phase9_ablation_v2_results.json`) is correct and reproducible. (2) dtype drift in engineered bundle caused fake comparison difference; fixed with `_normalize_dtypes()` in `src/novartis_bc/pipeline.py`. Updated Phase 9/10 reports, MASTER_WBS, memory, and added dtype-normalization test.
- Verified: `python -m pytest -q` -> 95 passed after Phase 10.1/11/12; 96 after Phase 13; 97 after Phase 14; 98 after Phase 15; 99 after Phase 16/17; 101 after Phase 18. Baseline raw (audit mode, 287, GroupKFold USUBJID, seed=42, CoxPH penalizer=2.0) reproduced twice identically: folds [0.583963,0.583622,0.566902,0.574668,0.592247], mean 0.580281, std 0.008699. GroupKFold splits confirmed deterministic.
- Findings (honest): No pipeline/model discrepancy; documentation transcription error + dtype-drift encoding artifact. Primary exclusion guard remains enforced.
- Not verified: type-1, external validation, Kaggle, submission.
- First-submission preflight (2026-12-20, user authorized exactly ONE first Kaggle submission): BLOCKED before execution. Live checks confirmed no Kaggle credentials in any supported location (KAGGLE_API_TOKEN / KAGGLE_USERNAME / KAGGLE_KEY env vars, ~/.kaggle/access_token, ~/.kaggle/kaggle.json, project .env) and Kaggle CLI not installed (no `kaggle` on PATH; pip packages `kaggle`/`kagglehub` absent). `verify-auth` falsely reported `installed=true` because `check_kaggle_installed()` matched the word 'kaggle' inside the 'No module named kaggle' error text — defect fixed in the remediation below; auth was false regardless. No notebook packaged/pushed/run, no artifact downloaded, NO submission attempt made. User must configure credentials themselves (env var or ~/.kaggle/kaggle.json) and install the Kaggle CLI; never paste secrets into chat. Frozen Phase 18 candidate unchanged.
- Phase 11 executed: primary validated baseline (proxies excluded) mean 0.547869 std 0.017770 folds [0.564237,0.574037,0.533805,0.530238,0.537026] n=276; reproducible twice; artifact `artifacts/local/phase11/primary_baseline_results.json` (gitignored).
- Phase 12 executed: Day-99 engineered ablation; primary+all-engineered mean 0.564376 std 0.013834 (+0.0165 vs primary, near fold std); artifact `artifacts/local/phase12/longitudinal_ablation_results.json`. Not adopted yet.
- Phase 13 executed: penalizer sensitivity {1,2,5,10}; all-engineered CV better than primary at every setting (+0.012 to +0.017); coefficient sign consistency high but dominated by sparse AE/CTC/MH/SAE/CM category flags (provenance/timing caution). Artifact `artifacts/local/phase13/stability_results.json`. Not promoted.
- Phase 14 executed: pruned challenger (AE/CTC/MH/CM category blocks removed) mean 0.577255 std 0.024290 n=140, better than primary (0.547869) and all-engineered (0.564376); artifact `artifacts/local/phase14/pruning_results.json`. Not promoted yet.
- Phase 15 executed: pruned challenger reproducible, paired diff +0.0294 (5/5 folds better), better across penalizers; promoted as best reproducible type-2-only challenger (0.577255 ± 0.024290, n=140).
- Phase 16 executed: competition-ready local runner added (`scripts/run_pruned_challenger.py`, config flag `prune_uncertain_categories`); real CV matched Phase 15; local submission artifact validated (6 rows, finite, ids match). No Kaggle/submission.
- Phase 17 executed: descriptive type-1/domain-shift audit on visible test (3 type1/3 type2); missingness signals for MENOSTAT/STAGE* but n=3/domain; no type-1 validation possible; artifact `artifacts/local/phase17/domain_shift_descriptive.json`.
- Phase 18 executed: independently reproduced frozen 140-feature pruned challenger exactly (mean 0.577255 std 0.024290; folds [0.564749,0.610803,0.562207,0.547578,0.600939]); froze exact feature list (`PHASE18_FROZEN_CANDIDATE_FEATURES.json`); nested assessment selected pruned_140 in 5/5 outer folds; selection bias from earlier pruning decision remains; local submission artifact validated against actual test data; no Kaggle/submission. Report: `PHASE18_FINAL_SCIENTIFIC_VALIDATION.md`.
- Candidate classification: internally validated / competition-ready candidate (local artifact only). Not externally validated; type-1 not validated.
- Kaggle remediation (2026-12-21): audited existing client/workflow/CLI/tests without redesigning or duplicating them. Fixed `check_kaggle_installed()`/`get_kaggle_version()` to require exit code 0 and a successful stdout version (missing-module stderr no longer counts). Added standalone `verify-cli` workflow check and CLI command, 4 regression tests (missing module, successful version, `python -m kaggle` fallback, `verify_cli_install`), `kaggle>=1.8.0` dependency declaration, and docs for Python 3.11+ install, current token support, OAuth-only/env-pair limitations, separate checks, and secure Windows PowerShell credential setup. Verified: `python -m pytest -q` -> 105 passed, exit 0. Live separate checks: `verify-cli` installed=false/version=null/install_hint set; `verify-auth` installed=false/authenticated=false/token_source=none/username=null; `verify-access` success=false with `Kaggle CLI not installed`. No notebook packaged/pushed/run, no submission; frozen 140-feature candidate and submit guards unchanged. `ruff` not installed locally, so lint was not run.
- Kaggle slug fix (2026-12-21): root cause of the 404 was the configured slug `novartis-breast-cancer-progression-prediction-challenge`; official slug verified as `novartis-breastcancer` from the Kaggle competition URL and authenticated read-only CLI listing. Replaced the incorrect slug in `src/novartis_bc/kaggle_workflow.py`, `docs/research/NOVARTIS_KAGGLE_INTEGRATION.md`, and both notebook data-root fallback lists; added regression test asserting the official slug. Verified no remaining incorrect-slug occurrences. Full suite: `python -m pytest -q` -> 106 passed, exit 0. Separate live checks: `verify-cli` installed=true, version=`Kaggle CLI 2.2.5`; `verify-auth` authenticated=true, token_source=`project .env`; `verify-access` success=true with official train/test/longitudinal files listed. No notebook packaged/pushed/executed/downloaded, no submission attempt consumed, no credentials exposed; frozen Phase 18 140-feature candidate unchanged.
- Next concrete action: all pre-submission checks now pass; the single authorized first submission is ready but NOT started. On explicit continuation instruction, package/push/execute/download/validate full-test artifacts for the frozen final notebook, then submit exactly once. No second/final submission, no tuning from leaderboard feedback, no paid compute.
- Proposed vs completed / simulated vs real: all reported numbers from real local runs.

## Inspection Index
| Path | Purpose | Last inspected | Finding | Reread triggers |
|---|---|---|---|---|
| src/kaggle_client/client.py | generic Kaggle client | 2026-12-21 | CLI detection fixed; submit guard intact | detection/auth changes |
| src/novartis_bc/kaggle_workflow.py | Novartis Kaggle workflow | 2026-12-21 | official slug `novartis-breastcancer`; standalone verify-cli; no submit | slug/workflow change |
| scripts/kaggle_novartis.py | CLI | 2026-12-21 | verify-cli/auth/access/package/push/status/download commands | CLI change |
| docs/research/NOVARTIS_KAGGLE_INTEGRATION.md | integration doc | 2026-12-21 | official slug, runtime deps, token support, separate checks, secure Windows setup | slug/setup changes |
| notebooks/kaggle_baseline.ipynb, notebooks/kaggle_final.ipynb | Kaggle notebook wrappers | 2026-12-21 | data-root fallback now uses official slug first | notebook config change |
| requirements.txt | declared dependencies | 2026-12-21 | added kaggle>=1.8.0 for local CLI control | dependency change |
