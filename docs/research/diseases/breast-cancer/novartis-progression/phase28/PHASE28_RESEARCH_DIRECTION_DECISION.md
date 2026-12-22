# Phase 28 — Research Direction Decision

## Options
- **A Continue internal validation:** limited remaining value (AUC/calibration need sksurv/method work; main uncertainty already known).
- **B Obtain additional compatible clinical datasets / protocol docs:** highest scientific value.
- **C Develop alternative models:** not justified now (endpoint/evaluation uncertainty dominates; effect tiny/fragile).
- **D Pause model development:** appropriate until endpoint/data clarified.

## Decision (primary)
**Primary: Path B (endpoint/data acquisition & harmonization planning) + Path D (pause model development).**
Secondary: only minimal validation tooling if sksurv becomes available (A-lite), no new model tuning.

## Rationale
- CoxPH vs KM improvement is small and not defensible under refit uncertainty (OOB CI crosses zero).
- Calibration/AUC/clinical endpoint remain unresolved.
- Dataset adequate only for cautious internal exploration, not clinical/generalisation claims.
- Further model iteration risks false progress.

## Next scientifically justified phase
Phase 29 (if any): protocol/endpoint source recovery + external cohort harmonization spec (no model training), or install-approved sksurv metric validation only.
