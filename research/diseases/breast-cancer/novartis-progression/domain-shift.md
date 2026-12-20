# Domain Shift: STUDYTYPE 1 vs 2

## Evidence (measured)
- Training data contains only `STUDYTYPE = 2` (1,146/1,146).
- `THERAPY5` is all-zero in training (1,146/1,146).
- 60 baseline columns are all-zero/all-blank in training (alias columns for SAE/CTC/CM categories and therapy 5). These may be active in STUDYTYPE 1.
- `QRSINTERV` and `PRINTERV` are structurally unavailable for STUDYTYPE 1 (confirmed on placeholder test rows).
- Longitudinal coverage and missingness may differ by study type; visible test has only 6 rows, insufficient for distribution estimates.

## Hypotheses (not validated)
- STUDYTYPE 1 patients may have different treatment regimens (therapy 5, alias categories active).
- ECG QRS/PR absence implies a different ECG acquisition or de-identification in type 1.
- Risk profiles and progression dynamics may differ.

## What we cannot claim
- No labelled STUDYTYPE 1 outcomes exist in training. No validation metric for type 1 can be computed. Any statement about type-1 performance is a hypothesis.

## Mitigations implemented
- Retain alias columns (do not drop) so type-1 signal is not discarded.
- Add study-type-aware features (QRS/PR availability indicators).
- Use domain-aware validation where possible (distribution checks only).
- Document uncertainty; avoid overclaiming.