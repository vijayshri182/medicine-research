# Phase 32 — Type 1 vs Type 2 Transportability

## Observed (local audit, aggregate)
- Train: 1146 Type 2 only.
- Public test: 3 Type 1, 3 Type 2 (placeholder). Hidden test reported ~574 Type 2 / ~346 Type 1 (public page).
- Feature schema identical; target absent in test.
- Documented study shift: 60 trial-specific alias columns all-zero in train but active for Type 1; QRSINTERV/PRINTERV missing for Type 1 ECG. Local audit confirms small sample of this pattern.

## Assessment
- **Supervised Type 1 validation:** BLOCKED (no labeled Type 1).
- **Distribution/feature transportability:** UNRESOLVED/AT RISK due to study shift and no labeled Type 1.
- **Endpoint comparability Type 1 vs Type 2:** UNRESOLVED (same field names, but ascertainment/schedule/population may differ).

Conclusion: no transportability claim supported.
