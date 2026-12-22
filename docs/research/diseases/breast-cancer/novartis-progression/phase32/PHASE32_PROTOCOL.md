# Phase 32 Protocol

## Objective
Attempt Kaggle API acquisition of novartis-breastcancer materials; verify local dataset; audit endpoint/provenance evidence; decide if sponsor enquiry still required.

## Preflight (EXECUTED)
- Repo `C:\Vijay_GitHub\medicine-research`, branch `main`, start HEAD `2d5887b`, remote origin/main.
- Unrelated untracked: `scripts/run_phase9_ablation.py` preserved.
- Kaggle CLI 2.2.5 installed. API access check attempted (no credentials printed).

## Stage 1 result
- `kaggle competitions files -c novartis-breastcancer` failed: "Authentication required to call the Kaggle API" (exit 1). No credentials changed.
- Acquisition attempt stopped per instructions.

## Stage 2/3 fallback (local copy inspected)
- Existing local gitignored copy found at `novartis-breastcancer/` (19 CSV files). Schema/count/quality audit executed locally (aggregate only). No USUBJIDs/row-level data reported.

## Governance
No patient-level data committed. No credentials exposed. No Kaggle submission/upload. No model changes.
