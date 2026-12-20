# Novartis Breast Cancer Progression Prediction — Research Module

## Purpose
Dedicated research module for the Kaggle competition "Novartis - Breast Cancer Progression Prediction". Objective: rank patients by relative risk of earlier disease progression using baseline clinical information and the first 99 days of treatment information.

## Scope and boundaries
- Competition research only. Not clinical validation. Not a medical decision system.
- Research findings and model performance are not evidence that a model is clinically safe or suitable for patient treatment.
- All competition data remains in `novartis-breastcancer/` (git-ignored). Never committed.
- Reports committed to Git contain aggregate statistics and methodology only.

## Files
- `competition-overview.md` — rules, metric, submission format, constraints.
- `dataset-dictionary.md` — schema and column semantics.
- `data-quality-report.md` — aggregate audit findings (Phase 2+).
- `clinical-feature-analysis.md` — EDA (aggregate).
- `survival-analysis.md` — time-to-event EDA.
- `feature-engineering.md` — feature catalogue and Day-99 cutoff.
- `modelling-experiments.md` — candidates, results, ablations.
- `validation-strategy.md` — splits, metric, uncertainty.
- `domain-shift.md` — STUDYTYPE 1 vs 2 distribution analysis.
- `ensemble-and-submission.md` — ensembling and submission generation.
- `research-findings.md` — findings, limitations, open questions.

## Code
- `src/novartis_bc/` — reusable Python package.
- `tests/` — automated tests.
- `notebooks/` — Kaggle notebook(s).

## Status
Phase 1 (architecture + data protection) in progress.