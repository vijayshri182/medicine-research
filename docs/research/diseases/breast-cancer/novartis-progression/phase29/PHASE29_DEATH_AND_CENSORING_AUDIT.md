# Phase 29 — Death and Censoring Audit

## Documented (VERIFIED_FROM_DATASET_DOCUMENTATION)
- `PROGRESS=0` means right-censored without documented progression.
- `PROGRESSDAY` is time to progression or censoring.

## Not documented / unresolved
| Item | Status | Notes |
|---|---|---|
| Death counts as progression event | UNRESOLVED | No protocol/data dictionary statement found. |
| Death censored | UNRESOLVED | Possible in some definitions, not evidenced here. |
| Death as competing event | UNRESOLVED | No competing-risk fields provided. |
| Composite progression+death | UNRESOLVED | Cannot assume PFS composite. |
| Administrative censoring | UNRESOLVED | Not specified. |
| Loss to follow-up | UNRESOLVED | Not specified. |
| Withdrawal/treatment discontinuation | UNRESOLVED | Not specified. |
| Death without recorded progression | UNRESOLVED | Critical ambiguity. |

## Impact
This ambiguity blocks clinical endpoint certification and limits external harmonization (especially to TCGA PFI where death-with-tumor can be an event).
