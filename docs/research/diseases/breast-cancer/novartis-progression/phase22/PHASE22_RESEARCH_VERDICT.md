# Phase 22 — Research Verdict

## Question
Does the 414-feature all-engineered audit representation (labeled 287 in Phase 21 naming; actual current-build count 414) show a trustworthy improvement over frozen Phase 19.4?

## Evidence (executed)
- Frozen reference (A, 140): mean 0.577255, std 0.024290.
- Audit 414 (C): mean 0.588928, std 0.016062, delta +0.011673, better on 4/5 folds.
- Primary 403 (B): mean 0.564376, std 0.013834 (worse than frozen).
- Schedule-only diagnostic (J, 25): 0.526010 (weak alone).
- Missingness-only diagnostic (I, 6): 0.508136 (near chance).
- Audit minus schedule (S1, 389): 0.588140 (+0.010885) — gain largely remains.
- Audit minus missingness (S2, 408): 0.587981 (+0.010726) — gain largely remains.
- Audit minus schedule+missingness (S3, 383): 0.586495 (+0.009240) — gain largely remains.
- Audit minus schedule+missingness+Phase10 proxies+sparse uncertain blocks (S4, 109): 0.576152 (-0.001103, 2/5 better) — gain disappears.
- Clean eligible combined (L, 108): 0.576152 (-0.001103, 2/5 better) — no improvement.

## Verdict
**NOT PROMOTABLE / AUDIT-ONLY.**

- No direct outcome/ID/fold preprocessing leakage found.
- The apparent +0.0117 mean gain is not explained by schedule counts or missingness indicators alone; it is explained by the broader audit-only mass including Phase 10 missingness/provenance-risk proxy fields (HISTGRAD/RECSTATUS/META/METALOC) and sparse uncertain AE/CTC/MH/SAE/CM category blocks.
- When those audit-only/proxy/sparse components are removed (S4/L), performance returns to frozen-baseline level.
- 5-fold CV is not independent clinical validation; observed deltas are small relative to fold variability.
- Frozen Phase 19.4 remains the authoritative baseline.

## Promotion recommendation
Do not promote the 414 audit representation. Any future candidate must use an eligible, provenance-documented feature set and pass Phase 22 criteria. This is not Kaggle submission authorization.
