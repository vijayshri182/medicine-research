# Phase 33 — Endpoint Evidence Matrix (updated)

| Item | Classification | Evidence |
|---|---|---|
| PFS definition (formal) | UNRESOLVED | Kaggle uses "disease progression"/"progression-free survival" in overview text but no formal protocol/RECIST definition; not certified |
| Progression assessment criteria | UNRESOLVED | No RECIST/clinical/investigator detail |
| Death without documented progression | UNRESOLVED | PROGRESS=0 says censored without documented progression; death handling not specified |
| Censoring rules/reasons | PARTIALLY_VERIFIED (high-level) / UNRESOLVED (detail) | "Right-censored without documented progression" documented; reasons not |
| Day-99 landmark definition | VERIFIED_FROM_DATASET_DOCUMENTATION | PROGRESSDAY>99, features <=99, under observation past Day 99 |
| Source registry/trial identities | UNRESOLVED | No attribution; candidates unconfirmed |
| Type 1 vs Type 2 endpoint consistency | UNRESOLVED | Same field names; ascertainment/schedule unknown |
| Study-specific feature shifts/transportability | VERIFIED_FROM_DATASET_DOCUMENTATION | 60 alias cols zero in train active in Type 1; QRSINTERV/PRINTERV missing for Type 1 ECG; local audit confirms |

No changes to Phase 29-32 conclusions.
