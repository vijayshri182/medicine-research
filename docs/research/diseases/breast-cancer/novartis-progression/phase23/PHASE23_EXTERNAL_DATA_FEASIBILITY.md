# Phase 23 — External Validation Data Feasibility

## Objective
Assess feasibility of independent survival cohorts for external validation (no download of restricted data, no cost).

## Local/project evidence inspected
- Repo contains only the Kaggle Novartis competition dataset (`novartis-breastcancer/`) and derived research artifacts.
- No external cohort files or access credentials/manifests present.

## Feasibility assessment (high-level)
- **Potential public sources (metadata-level only):** TCGA-BRCA, METABRIC, GSE cohorts (Gene Expression Omnibus) may contain breast cancer outcomes; compatibility unknown without detailed endpoint/covariate mapping.
- **Major blockers:**
  - Endpoint compatibility: PROGRESS/PROGRESSDAY definition and origin unknown externally.
  - Covariate overlap: competition features (including study-specific coded fields, AE/ECG/QS/PRIOR* tables) unlikely to map directly to public omics/clinical cohorts.
  - Time-origin/censoring rule differences.
  - Access/licensing/DUA constraints for some clinical datasets.
  - No Type 1 labeled data in current project; external cohort would not resolve Type 1 label gap for this competition task.

## Verdict
**External validation is NOT currently feasible within this repo’s evidence and constraints.** A dedicated data-governance + harmonization effort would be required before any claim. No external data downloaded.
