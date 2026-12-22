# Phase 31 — Day-99 and STUDYTYPE Questions

## Day-99
| Question | Why needed | Resolving doc |
|---|---|---|
| Was Day-99 a pre-specified landmark or competition design choice? | Defines estimand | SAP/protocol/competition sponsor note |
| Required alive at Day 99? | Cohort definition | SAP |
| Required progression-free at Day 99? | Excludes early progressors | SAP |
| Required under observation at Day 99? | Censoring/selection | SAP |
| Were patients with progression/censoring <=99 excluded? | Matches dataset (PROGRESSDAY>99) | SAP/data extraction spec |
| Is prediction target conditional on Day-99 eligibility? | Model interpretation | SAP |
| Any immortal-time/selection bias assessment? | Validity | SAP/publication |

## STUDYTYPE
| Question | Why needed | Resolving doc |
|---|---|---|
| Are Type 1 and Type 2 from different studies/sources? Which IDs? | Provenance | Sponsor confirmation |
| Same endpoint definition and assessment? | Comparability | Protocols/SAPs |
| Same time origin? | Comparability | Protocols |
| Same censoring rules? | Comparability | SAPs |
| Same visit/assessment schedule? | Measurement bias | Protocols |
| Same feature collection/CRF? | Feature comparability | CRF/data dictionary |
| Same population eligibility? | Transportability | Protocols |
| Can Type 2-trained model be evaluated on Type 1 without adjustment? | Validation claim | SAP/statistical rationale |

Status: all UNRESOLVED.
