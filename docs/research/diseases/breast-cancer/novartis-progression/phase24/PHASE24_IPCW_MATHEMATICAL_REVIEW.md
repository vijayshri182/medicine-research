# Phase 24 — IPCW Brier Mathematical Review

## Reviewed code
`src/novartis_bc/validation/survival_metrics.py`

## Formula (implemented)
For fixed horizon `h`, predicted survival `S_hat(h|x_i)`:
- If event before/at horizon (`T_i <= h`, `delta_i==1`): contribution `(0 - S_hat(h|x_i))^2 / G(T_i-)`
- If observed beyond horizon (`T_i > h`): contribution `(1 - S_hat(h|x_i))^2 / G(h)`
- If censored before/at horizon (`T_i <= h`, `delta_i==0`): excluded (IPCW weight 0)

`BS(h) = (1/n) * sum_i w_i * (I(T_i>h) - S_hat(h|x_i))^2` over included cases (censored-before-horizon contribute 0 weight; denominator remains n as per implementation).

Censoring survival `G` is KM estimated from **training fold only** using censoring indicator `1-delta`.

## Convention
- `G(T_i-) = P(C >= T_i)` (left limit) used for event weights.
- `G(h) = P(C > h)` (right-continuous) used for at-risk-beyond-horizon.
- This matches Graf et al./Gerds-Schumacher IPCW Brier convention.

## Edge cases handled
- Empty eval set -> unsupported NaN.
- No evaluable observations at horizon -> unsupported NaN.
- Censoring survival clipped to 1e-6 for numeric stability (reported via weights/support).
- Support flag requires at_risk_at>=20, events_before>=10, G(h)>=0.05.

## Known limitations
- No scikit-survival library comparison (sksurv not installed). Independent manual reference + synthetic tests used instead.
- Denominator is n (full eval sample), standard for IPCW Brier; censored-before-horizon are excluded via zero weight.
- Ties handled via KM step function; boundary at exact horizon treated as event included / censored excluded by `<=h` rule (documented).
