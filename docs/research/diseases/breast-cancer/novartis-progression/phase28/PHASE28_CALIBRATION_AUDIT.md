# Phase 28 — Calibration Audit

## Existing evidence (Phase 25)
Pooled OOF 5-quantile bins with within-bin KM observed survival. Monotonicity violations 0. Descriptive only.

## Audit
- Raw event proportions not used as survival probabilities (KM used) — OK.
- Pooled OOF bins ignore fold structure and do not provide valid CIs for calibration slope/intercept.
- 1146 patients / 606 events total; per-horizon/group support limited for precise calibration claims.
- No recalibration performed (correct).

## Verdict
**NOT ESTABLISHED (descriptive only).** Adequate for exploratory check only; not reliable for clinical calibration claims.
