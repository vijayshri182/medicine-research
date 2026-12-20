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

## Verification (this session)
- Tests: `python -m pytest -q` -> 83 passed (includes kaggle client/workflow tests).
- Kaggle auth verification executed: installed=true, authenticated=false, token_source=none (no credentials configured in environment). Not fabricated.
- Competition access verification: NOT executed (blocked by missing auth). 
- Notebook packaging/kernel identification verified locally: baseline/final packaged with correct kernel refs, competition source `novartis-breast-cancer-progression-prediction-challenge`, internet disabled, private.
- Real notebook execution: NOT performed (no auth; also requires explicit run decision). No leaderboard submission.

## Known Defects / Blockers
- Kaggle credentials not configured in this environment; user must set `KAGGLE_API_TOKEN` or `~/.kaggle/kaggle.json`.
- Kaggle execution/model validation pending (WBS-9). Type-1 generalization not validated.

## Latest Session Handoff
- Date: 2026-12-20
- Changed: added `src/kaggle_client/*`, `src/novartis_bc/kaggle_workflow.py`, `scripts/kaggle_novartis.py`, tests, `docs/research/NOVARTIS_KAGGLE_INTEGRATION.md`; updated memory.
- Verified: 83 pytest pass; Kaggle auth checked (not configured); packaging verified for both notebooks.
- Not verified: competition access (no auth), kernel push/run/download (no auth), real Kaggle execution, leaderboard (intentionally not done).
- Next concrete action: configure Kaggle credentials, run `verify-auth` and `verify-access`, then push baseline/final kernels and download artifacts; share CV/fold metrics. No submission without explicit approval.
- Proposed vs completed / simulated vs real: all tests mocked; auth/packaging checks real local executions.

## Inspection Index
| Path | Purpose | Last inspected | Finding | Reread triggers |
|---|---|---|---|---|
| src/kaggle_client/client.py | generic Kaggle client | 2026-12-20 | adapted from IndianCoupleComedy; blocks competition submit | behavior change |
| src/novartis_bc/kaggle_workflow.py | Novartis Kaggle workflow | 2026-12-20 | packaging/auth/access/download/record; no submit | workflow change |
| scripts/kaggle_novartis.py | CLI | 2026-12-20 | verify/package/push/status/download commands | CLI change |
| docs/research/NOVARTIS_KAGGLE_INTEGRATION.md | integration doc | 2026-12-20 | setup/commands/safety | doc change |
