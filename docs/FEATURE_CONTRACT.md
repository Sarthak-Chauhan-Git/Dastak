# Feature and label contract (draft; verify with dataset)

**Grain:** one row per approved order. **Prediction cutoff:** order_approved_at. Only approve-time known inputs can be used in inference or training. Historical features must use as-of logic; labels used for a historical seller rate must already have matured at the cutoff.

## Target
Among delivered orders with valid promised and actual timestamps, late = 1 if actual delivery DATE > promised delivery DATE, else 0. Document date granularity, dataset timezone assumptions and the cutoff used. Cancelled/unshipped/missing actual outcomes are not silently treated as on-time. For a full population, define the evaluation horizon and report missing/censored outcomes and the resulting cohort limitation. Do not infer lateness from current status for unresolved orders.

## Candidate features
| Candidate | Rule |
|---|---|
| Approval weekday/hour, purchase-to-approval lag | Available at approval |
| Promised lead time | Only if promised date known at approval |
| Item count, total item price, freight totals | Use only if purchase records available by approval; aggregate to order |
| Seller/customer region or approximate distance | Verify geographic fields and their availability |
| Historical seller late rate | Only prior, matured labelled orders; avoid target leakage and smooth sparse counts |

## Forbidden or unverified future inputs
Actual delivery date, carrier handover time (if after approval), post-purchase reviews, final status, future cancellations, actual transit duration, full-period seller aggregates. Inspect payment timestamps before use. Keep order ID for lookup, not as a predictor. Future outcomes may be used only as labels/evaluation evidence.

## Validation
- Assert unique order_id in final feature table, and compare row counts before/after joins.
- Aggregate orders-items and other one-to-many tables separately before joining.
- Set explicit prediction cutoff; if availability cannot be established, exclude the feature.
- Chronological split by approval time. Train labels must be mature by training cutoff; validation labels mature by evaluation cutoff. Fit imputer/encoder/scaler on training only.
- Compare label coverage across cohorts and report test counts and dates.
- Never tune or choose thresholds against the final holdout.
