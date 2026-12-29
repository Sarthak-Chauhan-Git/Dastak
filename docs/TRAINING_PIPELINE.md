# Training pipeline

DAS-040 introduced the preprocessing workflow. The [current DAS-061 report](REPORT/README.md) describes the fitted preview and its validation results.

## Flow

```text
PostgreSQL approval-time snapshot
  → chronological split + label-maturity check
  → raw order inputs (labels stored separately)
  → feature allowlist and numeric validity checks
  → training-fitted outlier caps and missing-value handling
  → numeric scaling when selected + categorical encoding
  → estimator supplied during DAS-041
```

The feature snapshot remains experimental. Seller assignment, product attributes
and location revision timing are unverified. DAS-040 prepared the data. Subsequent benchmarks trained the classifiers.

## Leakage controls

- Train on approvals before 2018-04-01 with labels available before that date.
- Keep all validation approvals before 2018-06-01. Unknown outcomes remain null.
- Outcome, delivery time and label availability stay in metadata. The feature
  builder selects an explicit allowlist and excludes IDs from model inputs.
- Fit clipping limits, imputation, scaling and category encoding on training
  rows only. Apply the fitted pipeline to validation and inference.
- For model selection, fit a fresh pipeline on raw training inputs in every
  temporal fold. `walk_forward_folds` returns training indices, full validation
  queue indices and mature validation indices. Training labels must be available
  before the fold starts and validation labels before the fold ends.
- Label availability uses customer delivery time as a proxy. Actual status
  recording times are unavailable. This does not resolve snapshot timing bias.
- The previously inspected holdout is not a fresh confirmatory test set.

## Outliers and missing values

Invalid negative numeric values, impossible distances and invalid fractions are
marked missing and counted. Negative promised lead time is retained as an
already-due promise. An impossible purchase/approval sequence gets a missing lag
and a flag.

The upper 0.5% of approval lag, item count, price, freight, weight and volume is
capped using training quantiles. Each capped feature gets an indicator. Valid
extreme orders are retained because they may be important late cases. Missing
numeric values use training medians and binary missingness indicators. In the
scaled profile, only continuous values are standardized; clipping and
missingness indicators stay binary so rare flags do not become extreme values.
Categories use a missing token and one-hot encoding with unknown-category
handling.

Clipping is a configurable experiment. Pass `quantile=None` to compare an
unclipped pipeline before assuming clipping improves ranking. Geographic distance is left unclipped
within physical bounds.

## Scaling profiles

- `scaled` uses standard scaling for numeric features. This is useful for
  nearest-neighbor methods, regularized logistic regression and neural networks.
  One-hot categories, clipping indicators and missingness indicators remain
  unscaled.
- `tree` skips scaling. Tree splits generally depend on ordering, so scaling
  offers little benefit. Both profiles currently share the same clipping policy.

Scaling does not remove outliers. The model may still need class weighting or
other training decisions selected on validation data.

## Prepare locally

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m dastak.data.prepare_training_pipeline --prepare-snapshot --output artifacts/prepared/logistics_v3_new
```

The command refuses an existing output directory. The default output already
created for DAS-040 is `artifacts/prepared/logistics_v3`. It contains raw
feature inputs, separate metadata and labels, scaled and tree matrices,
fitted preprocessing pipelines, a quality report and a manifest.
Load only trusted local joblib files.

For training, construct `make_training_pipeline(estimator, profile="scaled")`
or use `profile="tree"` and fit it on the raw training inputs and their labels.
Do not use the already transformed matrices for cross-validation. The saved
preprocessing pipelines have a passthrough model step and contain no classifier.

## Measured preparation results

| Partition | Rows | Features per profile |
|---|---:|---:|
| Training | 60,442 | 124 |
| Validation queue | 13,844 | 124 |
| Validation with known labels | 11,180 | 124 |

The DAS-061 training report records 303 capped approval lags, 255 item counts,
301 prices, 303 freight values, 175 weights and 303 volumes. These counts
overlap across features. The 99.5th-percentile item-count cap is 4; the training
maximum is 21. Only 16 of 60,442 training orders lack weight and volume. No
valid rows were removed for outliers. The older DAS-040 artifacts retain their
original 123-feature preprocessing.
