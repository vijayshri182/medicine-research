# Phase 33 — Enquiry Submission Record

## Destination checked
- Vivli enquiries page: https://search.vivli.org/enquiries/ (inspected 2026-12-22 via browser)
- Page states: "To enquire about a study not listed on Vivli... please login with an existing account or create an account." Login/sign-up required.

## Submission status: **NOT SUBMITTED (BLOCKED — login/user interaction required)**

## Publish attempt (2026-12-22, user-approved text)
- **NOT POSTED**
- Blocker: Kaggle discussion page shows `Login / Sign Up` (no authenticated browser session visible). Per instructions, no login/account/credential changes or workarounds attempted.
- Draft unchanged.

## Why not submitted
- Vivli enquiry requires account login/sign-up. No account creation/login performed (no credentials; user-interaction required).
- No DUA/DSA/legal agreement accepted. No controlled-data request made.
- CSDR browser access had TLS cert error in desktop browser; not submitted there.

## User action needed
Log in to Vivli (or create account) and paste the prepared enquiry below at https://search.vivli.org/enquiries/, or use another approved official channel. Review before sending.

## Prepared enquiry wording (NOT SENT)
```
Subject: Documentation clarification request — Kaggle "Novartis - Breast Cancer Progression Prediction" (anonymized dataset)

Hello Vivli/Novartis data sharing team,

I am conducting a non-commercial academic reproducibility and survival-methods audit of the public Kaggle competition "Novartis - Breast Cancer Progression Prediction" (https://www.kaggle.com/competitions/novartis-breastcancer), which uses an anonymized Novartis-provided dataset. I am not attempting to de-anonymize data and will comply with competition rules.

The competition documentation already establishes: STUDYTYPE=2 observational registry and STUDYTYPE=1 interventional clinical trial; Day-99 landmark risk set (PROGRESSDAY>99; all features <= Day 99; baseline = treatment start Day 0); PROGRESS=1 documented disease progression, PROGRESS=0 right-censored without documented progression; PROGRESSDAY = days from baseline to progression or censoring.

To interpret the endpoint correctly, I request public documentation/links only (no patient-level or controlled clinical data) for the remaining material questions:
1. Original study identifier(s) for the Type 2 registry and Type 1 trial (or confirmation they cannot be shared).
2. Exact progression criteria (e.g., radiologic/clinical/investigator; RECIST version if applicable) and event-date derivation.
3. Death handling: is death without documented progression an event, censoring, or competing risk/composite?
4. Censoring rules/reasons and censoring-date derivation (last adequate assessment, administrative cutoff, withdrawal/loss to follow-up, treatment discontinuation, missing assessment).
5. Day-99 landmark operational definition (alive/progression-free/under observation required; exclusion of early events; conditional prediction population).
6. Whether Type 1 and Type 2 use the same endpoint definition, assessment schedule, and time-origin rules.
7. Public protocol/SAP/data dictionary links, if shareable.

I am not requesting patient-level data, controlled access, or any DUA/DSA. Thank you.
```
