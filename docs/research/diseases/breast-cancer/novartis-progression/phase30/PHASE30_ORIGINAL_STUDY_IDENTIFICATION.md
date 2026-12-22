# Phase 30 — Original Study Identification

## Result: C. PLAUSIBLE_STUDY_CANDIDATE_BUT_PROVENANCE_UNCONFIRMED (no source confirmed)

No public document explicitly links the Kaggle anonymized dataset to specific Novartis study IDs. De-anonymization is prohibited by Kaggle rules; only public provenance signals were used.

## Candidate studies (plausible, not confirmed)

### Candidate A — STUDYTYPE 2 (observational registry): RIBANNA (CLEE011ADE03, NCT06311383)
- Sponsor: Novartis. Germany, prospective non-interventional study. HR+/HER2- advanced BC. 1L ribociclib+AI/FUL, ET, CT cohorts. N=2610 enrolled; 1852 ribociclib cohort for effectiveness.
- Start 2017-10-09, completed 2025-03-10 (CT.gov). RIBANNA collected real-world routine-care data, PROs incl. EORTC QLQ-C30 (per AACR abstract). 
- **Matches:** observational registry; ribociclib-based regimens; advanced HR+/HER2- BC; routine care; EORTC QLQ-C30; large enough to yield 1146 Day-99 subset.
- **Contradicts/unknown:** Germany-only (but ethnicity field could be masked/coded); no public mention of Day-99 landmark extract, PROGRESS/PROGRESSDAY variable names, or Kaggle linkage; sample count differs (subset possible).
- Confidence: **PLAUSIBLE_CANDIDATE**.

### Candidate B1 — STUDYTYPE 1 (interventional trial): MONALEESA-2 (CLEE011A2301, NCT01958021)
- Phase 3 RCT, ribociclib+letrozole vs placebo+letrozole, postmenopausal HR+/HER2- advanced BC, N=668. PFS primary endpoint. Controlled clinical trial.
- **Matches:** interventional clinical trial; ribociclib-based; HR+/HER2- advanced BC; PFS/progression endpoint; Novartis sponsored; controlled trial.
- **Contradicts/unknown:** postmenopausal only (dataset includes pre/peri); no Day-99 landmark public; no explicit link; hidden test ~346 Type 1 (could be subset).
- Confidence: **PLAUSIBLE_CANDIDATE**.

### Candidate B2 — STUDYTYPE 1: MONALEESA-7 (CLEE011E2301, NCT02278120)
- Phase 3 RCT, pre/perimenopausal HR+/HER2- advanced BC, ribociclib+endocrine therapy. 
- **Matches:** includes pre/perimenopausal (fits MENOSTAT mix); interventional trial; ribociclib-based.
- **Contradicts/unknown:** no explicit link; subset/landmark unknown. Confidence: **PLAUSIBLE_CANDIDATE**.

### Candidate B3 — STUDYTYPE 1: MONALEESA-3 (CLEE011F2301, NCT02422615)
- Phase 3 RCT, postmenopausal, ribociclib+fulvestrant. Similar uncertainty. Confidence: **WEAK_CANDIDATE/PLAUSIBLE_CANDIDATE**.

## Why no confirmation
- No dataset attribution, NCT ID, protocol number, or publication links on Kaggle.
- Rules state anonymized and prohibit de-anonymization.
- Multiple Novartis ribociclib studies fit parts of the fingerprint.
