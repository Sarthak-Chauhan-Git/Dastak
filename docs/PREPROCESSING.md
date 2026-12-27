# Baseline preprocessing

`build_preprocessor()` in `src/dastak/features/preprocessing.py` returns an unfitted scikit-learn pipeline. Fit it on the mature training cohort only, then call `transform` for validation and test. Keep the fitted transformer with the eventual model.

## Feature choices

- `approval_lag_hours` is the time between purchase and approval. Both timestamps are available at approval.
- `approval_hour_sin`, `approval_hour_cos`, `approval_weekday_sin` and `approval_weekday_cos` encode the approval clock and weekday on a circle. This preserves adjacency across midnight and the week boundary. Source timestamps are treated as timezone-naive.
- The optional `promised_lead_days` feature uses the promised date communicated at purchase. Enable it through `build_classifier_pipeline(..., include_promised_lead=True)` with the source `order_estimated_delivery_date` column. The original-promise assumption is documented in [the feature contract](FEATURE_CONTRACT.md).
- `build_approval_features()` in `src/dastak/features/engineering.py` derives these columns from `order_approved_at` and `order_purchase_timestamp`. Missing purchases yield a missing lag; missing approvals and negative lags raise errors.
- `item_count`, `total_price` and `total_freight` are optional. Enable them with `include_item_features=True` only after confirming item records were available at approval. The default excludes them.
- IDs, labels and all other columns are dropped by the explicit feature allowlist. Keep targets separate from input features when calling the pipeline.
- A zero item count means no recorded item rows. When item features are enabled, the monetary totals for those orders become missing before imputation.

## Transformations

The numeric pipeline imputes missing values with training medians, adds indicators for columns missing during fitting, and standardizes using training means and scales. Indicators are standardized too. A column entirely missing during fitting is retained with a zero fill; review such columns before modeling. A column first missing at inference is imputed but receives no new indicator.

The baseline preserves extreme values. The training EDA showed a long price tail, and valid expensive orders can be important. Compare a log transformation or robust scaling using validation results if needed. No clipping or row removal is applied.

There are no categorical inputs in this initial feature set. If verified categorical features are added, use a training-fitted encoder with explicit handling for unseen categories. Class weighting and threshold selection belong to model experiments and validation.

## Usage

Given separate pandas DataFrames `train_orders`, `val_orders` and `test_orders` containing source timestamps

```python
from dastak.features.preprocessing import build_preprocessor
from dastak.features.engineering import build_approval_features

X_train = build_approval_features(train_orders)
X_val = build_approval_features(val_orders)
X_test = build_approval_features(test_orders)
preprocessor = build_preprocessor()
train_matrix = preprocessor.fit_transform(X_train)
val_matrix = preprocessor.transform(X_val)
test_matrix = preprocessor.transform(X_test)
```

`build_approval_features()` returns only the five approval features. If item
availability is verified and item features are enabled, join the order-level
aggregates to the matching rows before passing them to the preprocessor.

For model training, place the preprocessor before the estimator in a scikit-learn `Pipeline` so the fitted transformations stay with the model. Do not use test data to choose transformations. No model or persistent fitted artifact is created by this task.
