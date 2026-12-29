# Chronological split policy

Audited 2026-12-26 against the local PostgreSQL `dastak` schema using read-only queries. This historical policy defines the original candidate cohorts before training. See the [current pipeline](TRAINING_PIPELINE.md) for fitted preprocessing and cohort counts.

## Boundaries

Assign orders by `order_approved_at`, using half-open intervals and the source timestamps as stored. The CSV has no timezone offsets. Confirm the source timezone before making timezone-sensitive claims. Orders without approval timestamps are excluded (160).

| Cohort | Approval interval | Approved orders | Label rule |
|---|---|---:|---|
| Train | before 2018-04-01 | 66,476 | Delivered with a known label strictly before 2018-04-01 |
| Validation | 2018-04-01 through before 2018-06-01 | 13,844 | Delivered with a known label strictly before 2018-06-01 |
| Test | 2018-06-01 onward | 18,961 | Hold out; evaluate only after model selection and an observation cutoff is established |

These calendar boundaries give approximately 67% / 14% / 19% of approved orders before label filtering. They preserve time order and leave two months for validation. They were chosen using approval counts, without inspecting test label performance. The latest observed approval is 2018-09-03. The test window is bounded by the extract, whose snapshot time is unverified.

## Label maturity

Use the separate `order_labels` view. A label is available for this policy only when `late` is non-null and the actual customer delivery timestamp precedes the relevant cutoff. Delivery time is a proxy for when the outcome became known. The extract does not establish when status updates were recorded, so this is a retrospective assumption. At validation start, only mature training labels are eligible. At test start, only mature validation labels may inform model or threshold selection.

| Cohort | Approved | Unknown label in extract | Known label after or at cutoff | Mature before cutoff |
|---|---:|---:|---:|---:|
| Train | 66,476 | 2,244 | 3,778 | 60,454 |
| Validation | 13,844 | 265 | 2,384 | 11,195 |

Unknown outcomes remain unknown. Excluding unresolved or slow deliveries can bias the measured cohort toward faster deliveries. Report coverage and this limitation with evaluation results. Establish an observation cutoff and label horizon for the test set before final evaluation. Do not use test outcomes for tuning.

## Query pattern

This example selects eligible training IDs. Actual delivery time is used only to establish label maturity, and never as a predictor.

```sql
SELECT o.order_id
FROM dastak.orders AS o
JOIN dastak.order_labels AS l USING (order_id)
WHERE o.order_approved_at < timestamp '2018-04-01'
  AND l.late IS NOT NULL
  AND o.order_delivered_customer_date < timestamp '2018-04-01';
```

For validation, use approval `>= 2018-04-01` and `< 2018-06-01`, and delivery `< 2018-06-01`. For test, assign by approval `>= 2018-06-01` and reserve labels for final evaluation. Check unique order IDs and disjoint cohorts when implementing extraction.

## Preprocessing and evaluation

Fit imputation, scaling, encoding and any learned outlier treatment on training data only. Reuse the fitted transformations for validation and test. Inspect training distributions to choose transformations, and use validation for model and threshold selection. Keep the test set untouched until the final evaluation. Item attributes and promised date still require approval-time availability verification before use as predictors.
