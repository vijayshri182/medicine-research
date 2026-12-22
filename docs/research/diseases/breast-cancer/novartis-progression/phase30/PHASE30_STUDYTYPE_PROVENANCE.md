# Phase 30 — STUDYTYPE Provenance

## Dataset-documented
- STUDYTYPE=1: interventional clinical trial.
- STUDYTYPE=2: observational registry.
- Train all Type 2; hidden test includes both.

## Provenance investigation
- RIBANNA (NCT06311383) is a Novartis observational/non-interventional study (matches Type 2 description). PLAUSIBLE_CANDIDATE.
- MONALEESA-2/3/7 are Novartis interventional Phase 3 trials (match Type 1 description). PLAUSIBLE_CANDIDATEs.
- No explicit mapping published.

## Comparability
- Different design (routine care registry vs controlled trial) — documented by Kaggle.
- Endpoint/time-origin same field names, but ascertainment/schedule/population may differ: UNRESOLVED.
- Transportability of Type 2 evidence to Type 1: **NOT ESTABLISHED**. No labeled Type 1 outcomes.

## Verdict
STUDYTYPE meaning is documented at high level; original source studies unconfirmed.
