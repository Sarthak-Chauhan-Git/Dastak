# Feature and label contract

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

## Promised lead audit — 2026-12-27

The [Olist dataset page](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) identifies the source. A [published copy of the data dictionary](https://github.com/aduverger/olist/blob/master/data/README.md#olist_orders_dataset) describes the estimated delivery date as the estimate communicated at purchase. We treat it as available by approval, assuming the extract preserves the original promise. The extract does not provide revision history. Confirm this assumption before production use.

`promised_lead_days` is the promised calendar date minus the approval calendar date. A missing promise stays missing for training-fitted imputation. A negative value is retained to represent an already-due promise. Actual delivery time and final status remain excluded from features.

The mature training cohort contained 60,454 orders, with no missing promises or promises before the approval date. The observed lead ranged from 1 to 154 days. This check used training data only.

The item dictionary lists prices, freight and shipping limits but provides no item creation timestamp. Item aggregates are included in the experimental logistics snapshot only; approval-time availability is unverified.

The [composition and geography audit](BASELINE_RESEARCH.md#geography_audit) found complete state coverage in the mature training cohort, but seller assignment and location revision timing remain unverified. The research snapshot includes these features under an explicit unverified timing assumption. Production use requires point-in-time evidence.

## DAS-039 experimental logistics snapshot

The separate `dastak_logistics` schema and feature view support an experimental
time, geography, order and product feature set. Seller assignment, product
attributes and location revision timing remain unverified. The snapshot is
explicitly opt-in for research and does not change the frozen model contract.
See [logistics dataset](LOGISTICS_DATASET.md) for definitions and split boundaries.

See the [availability audit](INDEPENDENT_EVALUATION.md) for source evidence and unresolved timing assumptions.
