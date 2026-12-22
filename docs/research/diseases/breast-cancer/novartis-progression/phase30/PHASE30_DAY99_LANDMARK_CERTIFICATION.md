# Phase 30 — Day-99 Landmark Certification

## Verified from dataset documentation
- All patients in Day-99 landmark risk set (`PROGRESSDAY > 99`).
- Every patient remained under observation past Day 99.
- All features stop at Day 99; all feature `*DAY` values <= 99.

## Not certified
- Formal landmark-analysis protocol text: UNRESOLVED.
- Required to be progression-free vs merely under observation at Day 99: dataset says "remained under observation past Day 99" and "PROGRESSDAY>99" (implies no progression/censoring event by Day 99) — **PARTIALLY_VERIFIED by dataset text**.
- Early-event exclusion mechanism: implied by inclusion criterion, not protocol-certified.
- Selection bias/transportability: PRESENT by design (conditional cohort).

## Conclusion
Landmark is **dataset-documented** but not **primary-protocol-certified**.
