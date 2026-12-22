# Phase 31 — Endpoint Question Matrix

| Unresolved item | Existing evidence | Why insufficient | Exact question | Resolving document | Consequence if unresolved |
|---|---|---|---|---|---|
| PROGRESS definition | Kaggle: "documented disease progression" | No criteria | What clinical/radiologic criteria defined documented disease progression? | Protocol/SAP/CRF | Endpoint not certifiable |
| RECIST use | None | Not stated | Was RECIST used (version)? If not, what criteria? | Protocol/SAP | Cannot map to PFS/RECIST endpoints |
| Assessment method | None | Not stated | Investigator-assessed, BICR, or both? | Protocol/SAP | Bias/endpoint ambiguity |
| Composite event | None | Not stated | Did event include death, symptomatic deterioration, or new therapy? | Protocol/SAP | Wrong estimand |
| Confirmation rule | None | Not stated | Was progression confirmation required? | Protocol/SAP | Event-date ambiguity |
| Event date derivation | PROGRESSDAY days from baseline | No rule | How was progression/censoring date derived (visit date, scan date)? | SAP/CRF | Time-to-event error |
| Death without progression | PROGRESS=0 is censored without documented progression | Death handling unclear | Was death without documented progression censored or an event? | Protocol/SAP | PFS vs TTP ambiguity |
| Censoring reasons | "right-censored without documented progression" | No categories | What censoring reasons existed and how coded? | SAP/data dictionary | Informative censoring risk unknown |
| Last adequate assessment | None | Not stated | Was censoring at last adequate assessment? | SAP | Standard survival assumption unclear |
| Treatment start baseline | "treatment start (Baseline, Day 0)" | Not operationalized | Exact baseline date definition (first dose date?) | Protocol/data dictionary | Time-origin mismatch |
| Day-99 eligibility | PROGRESSDAY>99, features <=99 | No formal rule | Was Day-99 a formal landmark? Required alive/progression-free/under observation? | SAP/protocol | Selection/immortal-time ambiguity |
| Feature window | <=99 days | No extraction spec | Were any post-Day-99 data used in feature derivation? | Data dictionary/SAP | Leakage risk in reuse |

All answers UNRESOLVED pending primary documentation.
