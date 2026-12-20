# Master WBS — Novartis Breast Cancer Progression Prediction

## Status legend
NOT STARTED | READY | IN PROGRESS | REVIEW | REWORK | CLOSED | BLOCKED

## Work packages

| ID | Description | Status | Notes |
|---|---|---|---|
| WBS-0 | Repository & architecture assessment (Phase 0) | CLOSED | |
| WBS-1 | Module scaffolding + data protection (Phase 1) | CLOSED | |
| WBS-2 | Data audit pipeline + report (Phase 2) | CLOSED | |
| WBS-3 | Survival EDA + baseline Cox model (Phase 3) | CLOSED | |
| WBS-4 | Feature engineering & longitudinal analysis (Phase 4) | CLOSED | Day-99 cutoff |
| WBS-5 | Advanced models & domain-shift experiments (Phase 5) | CLOSED | Survival primary; surrogates experimental |
| WBS-6 | Validation, comparison, ensemble (Phase 6) | CLOSED | Domain-stratified metric enforced |
| WBS-7 | Kaggle notebook & submission pipeline (Phase 7) | READY (execution pending) | No submission |
| WBS-8 | Final audit, docs, tests, commit & push (Phase 8) | CLOSED | |
| WBS-9 | Kaggle execution & metric verification (external) | BLOCKED — USER AUTHORIZATION / credentials | No auth configured |
| WBS-10 | Phase 9 V2 clinical signal ablation (GroupKFold) | CLOSED | `a368224` |
| WBS-11 | Phase 10 provenance/missingness/leakage audit | CLOSED | `422b423` |
| WBS-12 | Phase 10.1 reproducibility discrepancy investigation | CLOSED | Report transcription error + dtype drift fixed; JSON authoritative |
| WBS-13 | Phase 11 primary validated baseline (proxies excluded) | CLOSED | 422b423-based; reproducible; see Phase 11 report |
| WBS-14 | Phase 12 Day-99 longitudinal ablation vs primary baseline | CLOSED | Small gains; not decisive; see Phase 12 report |
| WBS-15 | Phase 13 stability/penalizer sensitivity | CLOSED | All-engineered advantage stable; not promoted; see Phase 13 report |
| WBS-16 | Phase 14 provenance-aware pruning | CLOSED | Pruned challenger 0.5773; see Phase 14 report |
| WBS-17 | Phase 15 pruned challenger validation | CLOSED | Reproducible, better across penalizers; best type-2-only challenger |
| WBS-18 | Phase 16 competition-ready local challenger | CLOSED | Local submission artifact validated; no Kaggle/submission |
| WBS-19 | Phase 17 type-1 domain-shift descriptive audit | CLOSED | No type-1 validation; descriptive only |
| WBS-20 | Phase 18 final scientific validation & release readiness | CLOSED | Frozen 140-feature candidate; internally validated; local submission-ready; no Kaggle |

## Current approved baseline (primary validated, local, real)
- Model: CoxPHFitter (penalizer=2.0, l1_ratio=0.0), fold-contained preprocessing.
- CV: GroupKFold by `USUBJID`, n_splits=5, seed=42 (recorded; GroupKFold deterministic).
- Metric: Harrell C-index, **type-2-only** (training is STUDYTYPE=2 only). Type-1 NOT validated.
- Primary feature set: excludes `EXCLUDED_FROM_PRIMARY` (unverified post-baseline counts + missingness-risk/provenance-uncertain proxies: HISTGRAD, RECSTATUS1-3, META, METALOC1-6). Guard enforced in code.
- Reproducible audit-mode baseline (includes proxies, for audit only): mean 0.580281, std 0.008699, folds [0.583963,0.583622,0.566902,0.574668,0.592247], n=287 input features. Source: `artifacts/local/phase9/phase9_ablation_v2_results.json`.

## Outstanding methodological risks
- Type-1 performance not validated (no labelled type-1 training). Hidden test is mixed 1/2.
- No external validation.
- Proxies carry signal but are missingness/provenance-risk; excluded from primary.
- Many baseline category columns lack independent Day-99 provenance proof from package.
- Small fold differences (n=1146, 5 folds) are not reliable.

## Next justified phases (roadmap)
- Phase 11 (completed): primary-validated baseline (proxies excluded) with identical grouped CV; recorded as new approved baseline.
- Phase 12 (completed): longitudinal Day-99 features added small mean gains; all-engineered +0.0165 near fold std; not adopted yet.
- Phase 13 (completed): all-engineered advantage stable across penalizers; not promoted due small gain + sparse category provenance risk.
- Phase 14 (completed): pruned challenger mean 0.5773 (std 0.0243), better than primary/all-engineered; needs penalizer/stability validation before promotion.
- Phase 15 (active candidate): validate pruned challenger (penalizer sensitivity + reproducibility); promote if stable.
- Phase 13 (candidate): robustness/sensitivity (penalizer, feature stability, missingness handling) — only if justified.
- Phase 14 (candidate): domain-shift/type-1 risk analysis (no false validation).
- Kaggle execution only if credentials provided + concrete reason.

## Safety
- No Kaggle submission / no consuming submission attempts.
- No patient-level data committed. `novartis-breastcancer/` git-ignored.
- Main only.
