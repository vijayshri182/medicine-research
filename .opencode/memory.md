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
- Kaggle credentials not configured in this environment; user must set `KAGGLE_API_TOKEN` or `~/.kaggle/kaggle.json`.
- Kaggle execution/model validation pending (WBS-9). Type-1 generalization not validated.

## Latest Session Handoff
- Date: 2026-12-21
- Changed: Phase 10 provenance/missingness/leakage audit (local). Added `MISSINGNESS_RISK_PROXIES`/`EXCLUDED_FROM_PRIMARY` + guard (`assert_no_excluded_features`) in `src/novartis_bc/pipeline.py`; `PipelineConfig.include_excluded_for_audit` defaults False (primary validated excludes proxies). Updated `scripts/run_phase9_ablation_v2.py` to explicit audit mode. Added `tests/test_phase10_exclusions.py`. Report: `docs/research/diseases/breast-cancer/novartis-progression/PHASE10_DATA_PROVENANCE_AND_MISSINGNESS_AUDIT.md`. Machine-readable audit: `artifacts/local/phase10/phase10_audit.json` (gitignored).
- Verified: `python -m pytest -q` -> 94 passed. Real local audit stats/fold comparisons executed (GroupKFold, seed=42).
- Findings (honest): HISTGRAD/RECSTATUS1-3/META missingness associated with LOWER event rate (study-process/missingness signal, not clinical severity). METALOC1-6 no missingness. All audited proxies lack independent Day-99 provenance proof from package; classified B/C (not A). Proxies carry predictive signal in this dataset but are excluded from primary validated feature set due to provenance/missingness risk; removing them drops raw-baseline grouped CV (0.5803 -> 0.5479) in audit comparison — not treated as validated clinical lift.
- Not verified: type-1, external validation, Kaggle, submission; no external study documentation.
- Next concrete action: keep exclusion guard; only reconsider proxies with independent provenance/temporal documentation. No model proliferation/Kaggle/submission without explicit approval.
- Proposed vs completed / simulated vs real: all reported numbers from real local runs on real data (aggregate only).

## Inspection Index
| Path | Purpose | Last inspected | Finding | Reread triggers |
|---|---|---|---|---|
| src/kaggle_client/client.py | generic Kaggle client | 2026-12-20 | adapted from IndianCoupleComedy; blocks competition submit | behavior change |
| src/novartis_bc/kaggle_workflow.py | Novartis Kaggle workflow | 2026-12-20 | packaging/auth/access/download/record; no submit | workflow change |
| scripts/kaggle_novartis.py | CLI | 2026-12-20 | verify/package/push/status/download commands | CLI change |
| docs/research/NOVARTIS_KAGGLE_INTEGRATION.md | integration doc | 2026-12-20 | setup/commands/safety | doc change |
