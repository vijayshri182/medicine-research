# Phase 29 — STUDYTYPE Comparability (Type 1 vs Type 2)

## Known (VERIFIED_FROM_DATASET_DOCUMENTATION)
- `STUDYTYPE=2`: observational registry (all 1,146 training rows).
- `STUDYTYPE=1`: interventional clinical trial (present in hidden test; 3/6 downloaded placeholder rows).
- Hidden test has registry and trial patients (~574/346 per public overview snapshots; exact hidden counts not in download).
- Study shift: 60 trial-specific alias columns all-zero in train but active for Type 1 in test; some ECG fields always missing for Type 1.

## Comparison matrix
| Domain | Type 1 | Type 2 | Evidence |
|---|---|---|---|
| Original trial/source | Interventional clinical trial (name unknown) | Observational registry (name unknown) | Kaggle data page |
| Study period | UNKNOWN | UNKNOWN | UNRESOLVED |
| Disease stage | Advanced breast cancer (ribociclib-based) | Advanced breast cancer (ribociclib-based) | Kaggle overview |
| Subtype/treatment | Ribociclib-based; details unknown | Ribociclib-based; details unknown | Kaggle overview |
| Endpoint | PROGRESS/PROGRESSDAY same field names | PROGRESS/PROGRESSDAY same field names | Kaggle data page |
| Time origin | Baseline Day 0 (same convention) | Baseline Day 0 | Kaggle data page |
| Censoring | UNKNOWN | UNKNOWN | UNRESOLVED |
| Follow-up/schedule | UNKNOWN (likely protocolized) | UNKNOWN (routine care) | INFERRED general difference |
| Feature definitions | Some study-specific fields active | Some study-specific fields zero/missing | Kaggle data page |
| Population eligibility | UNKNOWN | UNKNOWN | UNRESOLVED |

## Transferability decision
- **Statistical transfer:** UNPROVEN. No labeled Type 1 training data.
- **Clinical transportability:** UNKNOWN/UNRESOLVED (different study designs/populations/ascertainment possible).
- **External validation:** Not performed.
- **Supervised validation for Type 1:** BLOCKED (0 labeled Type 1 rows).

Conclusion: Type 1 and Type 2 are **not assumed comparable**.
