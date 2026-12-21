# Phase 22 — Robustness Report

## Sensitivity summary
- A_frozen_140_reference: mean=0.577255 std=0.024290 delta=+0.000000 better_folds=0/5 n=140
- C_all_engineered_414_audit: mean=0.588928 std=0.016062 delta=+0.011673 better_folds=4/5 n=414
- S1_audit_minus_schedule: mean=0.588140 std=0.017079 delta=+0.010885 better_folds=4/5 n=389
- S2_audit_minus_missingness: mean=0.587981 std=0.015026 delta=+0.010726 better_folds=4/5 n=408
- S3_audit_minus_schedule_missingness: mean=0.586495 std=0.016145 delta=+0.009240 better_folds=4/5 n=383
- S4_audit_minus_schedule_missingness_proxy_sparse: mean=0.576152 std=0.023849 delta=-0.001103 better_folds=2/5 n=109
- L_clean_eligible_combined: mean=0.576152 std=0.023849 delta=-0.001103 better_folds=2/5 n=108
- I_missingness_only_diagnostic: mean=0.508136 std=0.029736 delta=-0.069119 better_folds=0/5 n=6
- J_visit_schedule_only_diagnostic: mean=0.526010 std=0.038201 delta=-0.051245 better_folds=1/5 n=25

## Interpretation
- 5 CV folds are not independent clinical studies; variance is meaningful.
- The 414 audit set's gain over frozen is sensitive to schedule/missingness/proxy/sparse features.
- Missingness-only and schedule-only diagnostics indicate process-related signal exists (diagnostic only, not promotable).
- No uncontrolled tuning was performed; experiments predeclared in script.
