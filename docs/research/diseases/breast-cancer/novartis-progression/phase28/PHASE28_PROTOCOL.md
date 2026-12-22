# Phase 28 Protocol

## Objective
Independent audit of Phases 24-27 evidence: bootstrap defensibility, uncertainty, IPCW validation, calibration, endpoint recovery, dataset adequacy, external-cohort feasibility, and research direction decision.

## Safety preflight (EXECUTED)
- Repo: `C:\Vijay_GitHub\medicine-research`, branch `main`, HEAD `0b9beae` at start.
- Dirty/untracked: only `scripts/run_phase9_ablation.py` (preserved).
- Frozen baseline `01fc2b8` present; Phase 24/25/26/27 commits preserved.
- No Kaggle credentials printed. No package installs. No Kaggle submission/upload. No paid compute.

## Work executed
- Code audit of `scripts/run_phase27_full_pipeline_bootstrap.py`, `src/novartis_bc/validation/survival_metrics.py`, `src/novartis_bc/pipeline.py`.
- Reproduced reference deltas (365d -0.0015821393981787113, 730d -0.004699265533958397).
- Ran `scripts/run_phase28_bootstrap_audit.py` (30 paired replicates): compared unweighted vs weighted IPCW censoring KM; synthetic weight-equivalence and IPCW edge-case checks.
- Preprocessing weighting sensitivity (20 replicates): unweighted prep vs duplicated-row prep (proxy weighted prep).
- Repeated GroupKFold check (seeds 42-46) — found non-informative (GroupKFold deterministic by groups).
- Added backward-compatible `train_weights` to `ipcw_brier_score`/`_km_survival` (no behavior change when None).
- Tests added/passed; full suite passed.

## Not executed / blocked
- scikit-survival library equivalence / time-dependent AUC (not installed; no install).
- Full nested CV/bootstrap (computationally heavier; OOB+CV evidence already shows fragility).
- New external data download/use.
- Original protocol PDF recovery beyond public dataset page (no authoritative primary protocol found in accessible public source during this pass).
