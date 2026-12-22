# Phase 32 — Endpoint Evidence Matrix

| Claim | Status | Evidence | Notes |
|---|---|---|---|
| PROGRESS=1 = documented disease progression | VERIFIED_FROM_DATASET_DOCUMENTATION | Kaggle data page | Exact criteria not given |
| PROGRESS=0 = right-censored without documented progression | VERIFIED_FROM_DATASET_DOCUMENTATION | Kaggle data page | Censoring reasons not given |
| PROGRESSDAY = days from Baseline to progression or censoring, >99 | VERIFIED_FROM_DATASET_DOCUMENTATION | Kaggle data page + local audit (min 100, all >99) | Baseline = treatment start Day 0 |
| Day-99 landmark risk set | VERIFIED_FROM_DATASET_DOCUMENTATION | Kaggle data page + local audit | Formal protocol not recovered |
| Endpoint is PFS / RECIST 1.1 | UNRESOLVED | No primary protocol/SAP | Do not claim PFS |
| Death without progression = event | UNRESOLVED | No protocol/SAP | Blocks PFS equivalence |
| Censoring rules/reasons | UNRESOLVED | No protocol/SAP | - |
| Assessment schedule / adjudication | UNRESOLVED | No protocol/SAP | - |
| Time origin operationalized (first dose etc.) | PARTIALLY_VERIFIED (treatment start Day 0) | Kaggle data page | Not protocol-certified |

No new endpoint evidence obtained from local files or API (API inaccessible).
