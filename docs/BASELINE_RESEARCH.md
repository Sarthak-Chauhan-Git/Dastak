# Baseline research history

This reference preserves the earlier time-only and data-audit reports. The current logistics workflow is described in [the documentation index](README.md). Historical proposals and results describe their original experiments.

## Contents

- [Local Olist data audit](#data_audit)

- [Order composition and geography audit](#geography_audit)

- [Baseline preprocessing](#preprocessing)

- [Baseline training](#baseline_training)

- [Classifier benchmarking](#benchmarking)

- [Fixed-follow-up evaluation policy — proposal](#followup_policy)

- [30-day sensitivity benchmark](#sensitivity_30d)

- [Operational evaluation policy](#operational_evaluation)

- [Full-queue validation benchmark](#full_queue_benchmark)

- [Validation calibration and error analysis](#calibration_analysis)


<a id="data_audit"></a>

## Local Olist data audit


Audited 2026-12-26 using the repository's Python 3.13.9 environment and pandas. Counts describe the local CSVs in `data/raw/`; no raw records are included here. Source version, download date, checksum and applicable terms still need to be recorded. The README links the Olist dataset page.

## Inventory

| File | Rows | Columns | Candidate key |
|---|---:|---:|---|
| `olist_orders_dataset.csv` | 99,441 | 8 | `order_id` |
| `olist_customers_dataset.csv` | 99,441 | 5 | `customer_id` |
| `olist_order_items_dataset.csv` | 112,650 | 7 | `order_id`, `order_item_id` |
| `olist_order_payments_dataset.csv` | 103,886 | 5 | `order_id`, `payment_sequential` |
| `olist_order_reviews_dataset.csv` | 99,224 | 7 | No unique review ID observed |
| `olist_products_dataset.csv` | 32,951 | 9 | `product_id` |
| `olist_sellers_dataset.csv` | 3,095 | 4 | `seller_id` |
| `olist_geolocation_dataset.csv` | 1,000,163 | 5 | ZIP prefix is nonunique |
| `product_category_name_translation.csv` | 71 | 2 | `product_category_name` |

All listed candidate keys except review ID and geolocation ZIP prefix had zero null keys and zero duplicate rows beyond the first occurrence. `review_id` has 814 extra occurrences, and ZIP prefix has 981,148. A review ID can span multiple orders. Do not assume either is a unique join key.

## Relationships and coverage

No unmatched non-null references were found for orders → customers, items → orders/products/sellers, payments → orders or reviews → orders. Orders without items, payments and reviews respectively numbered 775, 1 and 768. Orders with multiple corresponding rows numbered 9,803, 2,961 and 547.

Aggregate items and payments separately to one row per order before joining. Use a left join to preserve the order cohort and distinguish missing aggregates from zero. Geolocation needs an explicit aggregation or deduplication policy before joining by ZIP prefix.

## Order timestamps

| Column | Missing | Earliest | Latest |
|---|---:|---|---|
| `order_purchase_timestamp` | 0 | 2016-09-04 | 2018-10-17 |
| `order_approved_at` | 160 | 2016-09-15 | 2018-09-03 |
| `order_delivered_carrier_date` | 1,783 | 2016-10-08 | 2018-09-11 |
| `order_delivered_customer_date` | 2,965 | 2016-10-11 | 2018-10-17 |
| `order_estimated_delivery_date` | 0 | 2016-09-30 | 2018-11-12 |

No non-null timestamp failed parsing, and no approval preceded purchase. Timezone is unspecified in the CSV; confirm assumptions before production-style interpretation. Status counts were delivered 96,478, shipped 1,107, canceled 625, unavailable 609, invoiced 314, processing 301, created 5 and approved 2.

For a provisional delivered, approved cohort with both delivery timestamps present, 96,456 orders qualify and 6,534 have actual delivery calendar date after the promised date. Fourteen delivered orders lack approval. These are audit counts, not model results. Exclude missing approval from approval-time modeling and retain unknown outcomes as unknown.

## Availability and next steps

Approval time is the prediction cutoff. Purchase/approval timestamps are suitable for lag and calendar features when present. Verify whether promised date and item, seller and customer attributes were available at approval before using them. The item table has no item creation timestamp, so availability cannot be established from this extract alone. Actual delivery, carrier handover, reviews and final status are excluded from predictors. Historical rates require labels mature before each cutoff.

Next, design the order-grain SQL rollup and validate against the synthetic fixtures. Record dataset provenance and define chronological label-maturity windows before training.

## Reproduce the checks

From the repository root, run this in PowerShell. It prints schemas and aggregate checks only.

```powershell
@'
import pandas as pd
from pathlib import Path

files = {p.name: pd.read_csv(p, low_memory=False) for p in Path('data/raw').glob('*.csv')}
def table(name):
    return files[f'olist_{name}_dataset.csv']

for name, df in sorted(files.items()):
    print(name, len(df), list(df.columns))
keys = {'orders':['order_id'], 'customers':['customer_id'],
        'order_items':['order_id','order_item_id'],
        'order_payments':['order_id','payment_sequential'],
        'order_reviews':['review_id'], 'products':['product_id'],
        'sellers':['seller_id'], 'geolocation':['geolocation_zip_code_prefix']}
for name, cols in keys.items():
    df = table(name)
    print(name, 'null keys', df[cols].isna().any(axis=1).sum(),
          'extra duplicates', df.duplicated(cols).sum())
for a, col, b, key in [('orders','customer_id','customers','customer_id'),
    ('order_items','order_id','orders','order_id'),
    ('order_items','product_id','products','product_id'),
    ('order_items','seller_id','sellers','seller_id'),
    ('order_payments','order_id','orders','order_id'),
    ('order_reviews','order_id','orders','order_id')]:
    values = table(a)[col].dropna()
    print(a, col, 'unmatched', (~values.isin(table(b)[key])).sum())
orders = table('orders')
for col in ['order_purchase_timestamp','order_approved_at',
            'order_delivered_carrier_date','order_delivered_customer_date',
            'order_estimated_delivery_date']:
    t = pd.to_datetime(orders[col], errors='coerce')
    print(col, 'missing', orders[col].isna().sum(), 'invalid',
          (orders[col].notna() & t.isna()).sum(), t.min(), t.max())
for name in ['order_items','order_payments','order_reviews']:
    ids = table(name).order_id
    print(name, 'absent', (~orders.order_id.isin(ids)).sum(),
          'multiple', (ids.value_counts() > 1).sum())
approved = pd.to_datetime(orders.order_approved_at)
purchase = pd.to_datetime(orders.order_purchase_timestamp)
actual = pd.to_datetime(orders.order_delivered_customer_date)
promised = pd.to_datetime(orders.order_estimated_delivery_date)
eligible = orders.order_status.eq('delivered') & approved.notna() & actual.notna() & promised.notna()
print('approval before purchase', (approved < purchase).sum())
print(orders.order_status.value_counts())
print('eligible', eligible.sum(), 'late', (eligible & (actual.dt.normalize() > promised.dt.normalize())).sum())
print('translation duplicate keys', files['product_category_name_translation.csv'].duplicated(['product_category_name']).sum())
'@ | .\.venv\Scripts\python.exe -
```


<a id="geography_audit"></a>

## Order composition and geography audit


Audited 2026-12-27 using mature training IDs from read-only PostgreSQL and the local item, customer, seller and geolocation CSVs. No validation or test outcomes were queried. These additional tables were not imported into PostgreSQL.

## Coverage and cardinality

| Check | Result |
|---|---:|
| Mature training orders | 60,454 |
| Matching item rows | 69,094 |
| Orders without recorded items | 0 |
| Multi-item orders | 6,097 |
| Orders with multiple distinct sellers | 685 |
| Missing customer state, orders | 0 |
| Missing seller state, item rows | 0 |
| Orders with at least one known cross-state item | 39,505 |
| Geolocation ZIP prefixes associated with multiple states, full geolocation file | 8 |
| Customer ZIP unmatched to geolocation, orders | 157 |
| Seller ZIP unmatched to geolocation, item rows | 181 |

The audit checked unique order IDs, item composite keys, customer IDs and seller IDs. Customer and seller joins were validated as many-to-one. Multiple sellers can contribute to one order. A future geography feature needs an explicit order-level aggregation rule, such as the fraction of items crossing state boundaries. ZIP prefixes are nonunique, so a direct geolocation join can multiply rows.

## Availability decision

The [published Olist dictionary copy](https://github.com/aduverger/olist/blob/master/data/README.md) describes items purchased, customer delivery location and sellers who fulfilled orders. It does not establish item creation, seller assignment or location revision times.

- **Item count, price, freight:** Plausible purchase-time inputs. The extract lacks an as-of item snapshot, so keep them out of the current benchmark.
- **Customer state:** Linked to the order's customer ID and described as the delivery location. Plausibly known at checkout, with no revision history in the extract.
- **Seller state and cross-state composition:** Require the seller assignment at approval and a point-in-time seller location. The extract does not verify either.
- **Distance:** Requires a documented ZIP aggregation method and verified locations. Geographic coverage is incomplete.

Keep these candidates out of the current model until source lineage or an approval-time snapshot supports their use. No model was refitted for this audit.

## Reproduce coverage checks

Run from the repository root in PowerShell. The script prints aggregate counts only.

```powershell
@'
from dotenv import dotenv_values
from urllib.parse import urlsplit
import pandas as pd
import psycopg

url = dotenv_values('.env').get('DATABASE_URL', '').replace('postgresql+psycopg://', 'postgresql://', 1)
if urlsplit(url).hostname not in {'localhost', '127.0.0.1', '::1'}:
    raise SystemExit('Local PostgreSQL required')
with psycopg.connect(url, connect_timeout=5) as conn:
    conn.execute('SET TRANSACTION READ ONLY')
    rows = conn.execute("""SELECT o.order_id, o.customer_id FROM dastak.orders o
        JOIN dastak.order_labels l USING(order_id)
        WHERE o.order_approved_at < timestamp '2018-04-01'
          AND l.late IS NOT NULL AND o.order_delivered_customer_date < timestamp '2018-04-01'""").fetchall()
orders = pd.DataFrame(rows, columns=['order_id', 'customer_id']).astype('string')
def read(name, cols):
    return pd.read_csv('data/raw/olist_' + name + '_dataset.csv', dtype='string', usecols=cols)
items = read('order_items', ['order_id', 'order_item_id', 'seller_id'])
items = items[items.order_id.isin(orders.order_id)]
customers = read('customers', ['customer_id', 'customer_state', 'customer_zip_code_prefix'])
sellers = read('sellers', ['seller_id', 'seller_state', 'seller_zip_code_prefix'])
assert not orders.order_id.duplicated().any()
assert not items.duplicated(['order_id', 'order_item_id']).any()
oc = orders.merge(customers, on='customer_id', how='left', validate='many_to_one')
detail = items.merge(sellers, on='seller_id', how='left', validate='many_to_one')
detail = detail.merge(oc[['order_id', 'customer_state']], on='order_id', how='left', validate='many_to_one')
known = detail.customer_state.notna() & detail.seller_state.notna()
cross = detail.loc[known & detail.customer_state.ne(detail.seller_state).fillna(False), 'order_id'].nunique()
geo = read('geolocation', ['geolocation_zip_code_prefix', 'geolocation_state'])
states = geo.groupby('geolocation_zip_code_prefix').geolocation_state.nunique()
print('orders, items, no items', len(orders), len(items), (~orders.order_id.isin(items.order_id)).sum())
print('multi-item, multi-seller', (items.groupby('order_id').size() > 1).sum(),
      (items.groupby('order_id').seller_id.nunique() > 1).sum())
print('missing customer/seller states, cross-state orders', oc.customer_state.isna().sum(),
      detail.seller_state.isna().sum(), cross)
print('multi-state ZIPs, unmatched customer/seller ZIPs', (states > 1).sum(),
      (~oc.customer_zip_code_prefix.isin(states.index)).sum(),
      (~detail.seller_zip_code_prefix.isin(states.index)).sum())
'@ | .\.venv\Scripts\python.exe -
```


<a id="preprocessing"></a>

## Baseline preprocessing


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


<a id="baseline_training"></a>

## Baseline training


Run from the repository root in PowerShell with the local database configured in `.env`.

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m dastak.train --daily-capacity 20
```

The entry point reads mature training and validation orders from PostgreSQL in a read-only transaction. It excludes test orders. The SQL follows [the split policy](SPLIT_POLICY.md). The model uses approval lag and cyclic approval hour and weekday features. Item aggregates remain excluded pending availability verification.

The training pipeline builds features, fits imputation and scaling on training data, then fits logistic regression. A constant-probability classifier provides a comparison. Validation reports average precision, Brier score, precision, recall and F1 at a fixed 0.5 threshold, plus daily capacity precision and recall. The threshold is not tuned in this run.

The default capacity of 20 reviews per day is a simulation assumption. The queue ranks labelled, mature validation orders by score, with order ID breaking ties. This approximates review capacity and can differ from a queue containing all approved orders. Constant-score capacity results depend on the tie-break rule.

Each run creates a new directory under `artifacts/baseline/` with `logistic_pipeline.joblib` and `validation_metrics.json`. These files remain local and are ignored by Git. Use `--output-dir` to select a new directory. Existing directories are refused. Load only trusted joblib files.

The saved pipeline accepts a DataFrame with `order_approved_at` and `order_purchase_timestamp` in source time. It produces probabilities through `predict_proba`. Keep the package and dependency versions compatible when loading it. The final test set remains reserved for a later evaluation after model selection and the observation cutoff are fixed.

Delivery time is a proxy for label maturity. The mature labelled cohort can favor faster deliveries and does not represent every approved order. These limitations also apply to the reported metrics.

## First validation run

Run `20261227T063105057941Z` used 60,454 training orders and 11,195 mature validation orders. Results are local validation measurements.

| Metric | Constant | Logistic regression |
|---|---:|---:|
| Average precision | 0.0248 | 0.0295 |
| Brier score | 0.02543 | 0.02560 |
| Precision at 0.5 | 0.0000 | 0.0000 |
| Recall at 0.5 | 0.0000 | 0.0000 |
| Recall at 20 reviews/day | 0.0899 | 0.1511 |
| Precision at 20 reviews/day | 0.0233 | 0.0392 |

The validation late rate was 2.48%. Logistic ranking improved average precision and capacity recall in this run, while its Brier score was slightly worse. The fixed 0.5 threshold identified no late orders. The constant model's capacity result depends on the ID tie-break. The test cohort was not evaluated.


<a id="benchmarking"></a>

## Classifier benchmarking


Run from the repository root in PowerShell with the local PostgreSQL connection configured.

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m dastak.benchmark --daily-capacity 20
```

The benchmark compares a constant prior, logistic regression, a decision tree, a random forest and histogram gradient boosting. All use the same approval-time features, training-only preprocessing and chronological cohorts. Parameters are fixed for this first comparison. The test cohort is excluded.

Results are saved to a new directory under `artifacts/benchmarks/` as `comparison.csv` and `comparison.json`. The JSON records parameters and library versions. Use `--output-dir` for a different new directory. Existing directories are refused. Training time is measured on the current machine and can vary.

The table is ordered by recall at daily review capacity, then average precision. Review precision, Brier score and training time alongside that ranking. Capacity is simulated on mature labelled validation orders, which can differ from the full operational queue. Constant-model ties are broken by order ID. The fixed 0.5 threshold metrics are also recorded.

Add `--promised-lead` to include the audited promised lead time feature. The default preserves the original feature set for comparison. The JSON records whether the feature was enabled. See [feature availability](FEATURE_CONTRACT.md) for the assumption about the original promise.

These results support candidate selection. Repeated comparisons can overfit validation, so reserve the final test cohort until the model and evaluation policy are fixed. Additional approval-time features still need verification before inclusion.

## First benchmark

Run `20261227T070608814203Z` used 60,454 training orders and 11,195 mature validation orders. Daily capacity was 20. Fit times are specific to this machine.

| Model | Average precision | Recall at capacity | Precision at capacity | Brier | Fit seconds |
|---|---:|---:|---:|---:|---:|
| Logistic regression | 0.0295 | 0.1511 | 0.0392 | 0.02560 | 0.14 |
| Random forest | 0.0275 | 0.1331 | 0.0345 | 0.02653 | 5.97 |
| Histogram gradient boosting | 0.0255 | 0.1187 | 0.0308 | 0.02636 | 0.62 |
| Decision tree | 0.0250 | 0.1151 | 0.0299 | 0.02844 | 0.36 |
| Constant prior | 0.0248 | 0.0899 | 0.0233 | 0.02543 | 0.26 |

Logistic regression led the candidates on capacity recall and average precision in this run. The constant prior had the lowest Brier score. The validation late rate was 2.48%, and the maturity filter can bias this cohort. Keep logistic regression as the current reference while investigating additional verified approval-time features. These results do not establish final test performance.

## Promised-lead comparison

Run `20261227T071046360521Z` used `--promised-lead` with the same 60,454 training and 11,195 validation orders. The additional feature is calendar days from approval to the promised delivery date. See the availability assumption in [the feature contract](FEATURE_CONTRACT.md).

| Model | Average precision | Recall at capacity | Precision at capacity | Brier | Fit seconds |
|---|---:|---:|---:|---:|---:|
| Logistic regression | 0.0300 | 0.1583 | 0.0411 | 0.02569 | 0.25 |
| Random forest | 0.0280 | 0.1331 | 0.0345 | 0.02643 | 5.89 |
| Histogram gradient boosting | 0.0287 | 0.1151 | 0.0299 | 0.02674 | 0.70 |
| Decision tree | 0.0267 | 0.1151 | 0.0299 | 0.02715 | 0.53 |
| Constant prior | 0.0248 | 0.0899 | 0.0233 | 0.02543 | 0.32 |

Logistic regression improved from 0.1511 to 0.1583 capacity recall and from 0.0295 to 0.0300 average precision. Its Brier score worsened slightly. This small validation difference does not establish a durable improvement. The final test cohort remains reserved.


<a id="followup_policy"></a>

## Fixed-follow-up evaluation policy — proposal


Audited 2026-12-27 on train and validation approvals. The existing split and trained models remain unchanged. This proposal measures feasibility and does not establish final test performance.

## Definition

For approval time `t`, horizon `H` days and cohort cutoff `C`, require `t + H <= C`. Training uses `C = 2018-04-01` and validation uses `C = 2018-06-01`. A label is observed within the window when the existing label is known and customer delivery is in `[t, t + H)`. Keep the existing calendar-date late definition. Delivery before approval is invalid and excluded.

Report three separate reasons for missing labels among full-follow-up orders

- Unknown label in the extract, including unresolved or non-delivered orders.
- Known delivery at or after the horizon.
- Invalid delivery before approval.

Orders without a complete window before `C` are excluded from this comparison and counted separately. The extract has no verified outcome-recording timestamp. Delivery is a proxy for label availability. All timestamps use the source's timezone-naive representation.

## Candidate comparison

| Horizon | Cohort | Full window / approvals | Observed / full window | Unknown | After window | Invalid | Observed late |
|---|---|---:|---:|---:|---:|---:|---:|
| 14 days | Train | 63,299 / 66,476 | 39,725 / 63,299 | 2,162 | 21,400 | 12 | 68 |
| 14 days | Validation | 11,608 / 13,844 | 8,702 / 11,608 | 236 | 2,655 | 15 | 19 |
| 30 days | Train | 59,494 / 66,476 | 54,467 / 59,494 | 2,045 | 2,970 | 12 | 1,473 |
| 30 days | Validation | 7,184 / 13,844 | 6,792 / 7,184 | 145 | 232 | 15 | 142 |
| 60 days | Train | 52,257 / 66,476 | 50,217 / 52,257 | 1,863 | 167 | 10 | 2,676 |
| 60 days | Validation | 161 / 13,844 | 155 / 161 | 6 | 0 | 0 | 14 |

## Recommendation

Use 30 days as a **provisional sensitivity analysis**. It retains enough validation approvals for an initial comparison and covers more deliveries than 14 days. Sixty days gives more follow-up per order but leaves only 161 validation approvals with complete windows under the existing cutoff. A longer validation period or an explicit gap would be needed for a useful 60-day comparison.

The observed-label subset can still favor fast deliveries. A 30-day analysis estimates performance among orders with a known delivery within 30 days; it does not measure performance across every approved order. Report censoring and class counts alongside metrics. Unknown and out-of-window outcomes must never become on-time labels. Consider a separate outcome/horizon design for the full operational queue before final evaluation. Fix the policy before examining test outcomes.

## Reproduce

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m dastak.analysis.fixed_followup
```

The [visual audit](EDA/fixed_followup/index.html) includes figures and a CSV of counts. The query is read-only and excludes test approvals.


<a id="sensitivity_30d"></a>

## 30-day sensitivity benchmark


Run `20261227T085617611533Z` compares the existing evaluation policy with the proposed fixed 30-day subset. All models use the same approval features and promised lead feature, fixed parameters and chronological cutoffs. The final test cohort is excluded.

## Reproduce

```powershell
$env:PYTHONPATH = "src"
.\.venv\Scripts\python.exe -m dastak.sensitivity --days 30 --daily-capacity 20
```

Results are saved as `comparison.csv` and `comparison.json` in a new `artifacts/sensitivity/` run directory. The JSON includes model parameters and package versions.

## Cohorts

| Policy | Training orders / late | Validation orders / late |
|---|---:|---:|
| Original | 60,454 / 3,607 | 11,195 / 278 |
| Original train, fixed validation | 60,454 / 3,607 | 6,792 / 142 |
| Fixed 30 days | 54,467 / 1,473 | 6,792 / 142 |

The fixed subset requires a complete 30-day follow-up window before the cohort cutoff and a known delivery within that window. This selects a different population. The shared-validation scenario isolates the training-cohort change on the same validation rows.

## Validation results

| Policy | Model | Average precision | Recall at 20/day | Precision at 20/day | Brier |
|---|---|---:|---:|---:|---:|
| Original | Logistic | 0.03004 | 0.15827 | 0.04108 | 0.02569 |
| Original | Random forest | 0.02798 | 0.13309 | 0.03455 | 0.02643 |
| Original | Histogram gradient boosting | 0.02875 | 0.11511 | 0.02988 | 0.02674 |
| Original | Decision tree | 0.02670 | 0.11511 | 0.02988 | 0.02715 |
| Original | Constant | 0.02483 | 0.08993 | 0.02334 | 0.02543 |
| Original train, fixed validation | Logistic | 0.02790 | 0.17606 | 0.04464 | 0.02230 |
| Original train, fixed validation | Random forest | 0.02352 | 0.11268 | 0.02857 | 0.02305 |
| Original train, fixed validation | Decision tree | 0.02182 | 0.10563 | 0.02679 | 0.02361 |
| Original train, fixed validation | Histogram gradient boosting | 0.02163 | 0.09155 | 0.02321 | 0.02332 |
| Original train, fixed validation | Constant | 0.02091 | 0.07746 | 0.01964 | 0.02197 |
| Fixed 30 days | Histogram gradient boosting | 0.03958 | 0.16197 | 0.04107 | 0.02104 |
| Fixed 30 days | Decision tree | 0.03499 | 0.14085 | 0.03571 | 0.02078 |
| Fixed 30 days | Random forest | 0.03146 | 0.10563 | 0.02679 | 0.02078 |
| Fixed 30 days | Logistic | 0.03052 | 0.08451 | 0.02143 | 0.02088 |
| Fixed 30 days | Constant | 0.02091 | 0.07746 | 0.01964 | 0.02051 |

Histogram gradient boosting led the fixed-policy models on capacity recall in this run. On the same fixed validation rows, logistic recall fell from 17.61% to 8.45% when training also used the fixed policy. This is a sensitivity result, and 142 late validation orders limit confidence in the ranking.

Capacity is simulated on labelled rows. The comparison does not represent a full operational queue. Brier scores and average precision depend on class prevalence, so comparisons across different validation populations need care. The fixed subset favors deliveries within 30 days. Keep the existing policy unchanged until the intended outcome and evaluation population are agreed.


<a id="operational_evaluation"></a>

## Operational evaluation policy


## Scope

Score every approved order using only information available at approval. Simulate a daily batch review at the end of the approval day, with a capacity of 20 orders. Rank by descending risk, then ascending order ID for ties. Review all orders when fewer than 20 arrive. Each order consumes one slot. This is a provisional capacity assumption and does not simulate immediate review on arrival.

The source timestamps have no timezone. Use their stored calendar dates consistently. A production queue needs a defined business timezone, arrival and review timestamps, and a policy for orders already canceled at review time. The extract does not provide cancellation event times, so do not remove orders using final status.

## Outcomes and coverage

For delivered orders with a valid promise and delivery timestamp, late means the delivery date exceeds the promised date. A delivery before approval is invalid. For the development audit, a valid delivery must occur before the cohort cutoff. Training uses 2018-04-01 and validation uses 2018-06-01 as exclusive cutoffs. Deliveries at or after the cutoff are not yet observed at that cutoff. Canceled, unavailable, invalid and other unknown orders have no binary label. Final cancellation and unavailable statuses are descriptive extract values with unknown event timing.

Keep every approval in the ranking population. Do not label unknown orders as on time or remove them before selecting reviews. Report all approval and selected counts, known outcomes and their coverage, and the unknown categories. For known late orders selected (TP), report TP divided by all review slots used as observed yield, TP divided by selected orders with known labels as conditional precision, and TP divided by all known late orders as conditional recall. Report undefined ratios when a denominator is zero. Conditional metrics can be biased by missing outcomes. Calculate average precision and Brier score only on known outcomes and disclose that population. No full-queue binary accuracy or recall is identifiable from these labels alone.

## Development coverage

| Cohort | Approvals | Known late | Known on time | Delivered after cutoff | Invalid | Canceled in extract | Unavailable in extract | Other unknown | Review slots |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 66,476 | 3,607 | 56,835 | 3,778 | 12 | 357 | 558 | 1,329 | 9,036 |
| Validation | 13,844 | 278 | 10,902 | 2,384 | 15 | 38 | 22 | 205 | 1,160 |

The validation known-outcome coverage is 11,180 / 13,844 (80.76%). The audit has no model scores and therefore cannot establish review yield. See the [visual audit](EDA/operational_queue/index.html) and [counts](EDA/operational_queue/coverage.csv).

Run the read-only audit from the repository root with `PYTHONPATH=src` and `python -m dastak.analysis.operational_coverage`. On PowerShell set `$env:PYTHONPATH='src'` first. It queries development approvals only. The existing labelled-cohort benchmarks remain unchanged and cannot be interpreted as full-queue results.

## Limitations

An end-of-day batch uses all arrivals that day for ranking, so it measures a daily planning scenario. An online queue requires a separate sequential policy. Historical outcomes also do not establish whether reviewing an order would prevent a delay. A future evaluation needs event timestamps and explicit outcomes for cancellations and unresolved orders.


<a id="full_queue_benchmark"></a>

## Full-queue validation benchmark


## Method

The five fixed-parameter candidates use the same approval lag, cyclical approval time and promised lead features. The promised date is assumed to be the original promise, as documented in the feature contract. Training uses 60,442 valid deliveries observed before 2018-04-01. The prior benchmark included 12 additional deliveries before approval, which this run excludes as invalid.

Validation includes all 13,844 approvals from April and May 2018. Only valid deliveries observed before 2018-06-01 receive a label. There are 11,180 known outcomes, including 278 late orders. Each day selects up to 20 orders by score, with order ID breaking ties. The total is 1,160 reviews. Preprocessing is fitted on training only. No final test outcomes are queried.

## Results

| Model | Known late selected | Observed yield | Conditional recall | Known average precision | Known Brier |
|---|---:|---:|---:|---:|---:|
| Logistic regression | 40 | 3.45% | 14.39% | 0.03031 | 0.02575 |
| Random forest | 33 | 2.84% | 11.87% | 0.02728 | 0.02647 |
| Histogram gradient boosting | 32 | 2.76% | 11.51% | 0.02834 | 0.02685 |
| Decision tree | 30 | 2.59% | 10.79% | 0.02664 | 0.02686 |
| Constant prior | 25 | 2.16% | 8.99% | 0.02487 | 0.02546 |

Observed yield divides known late selections by all reviews. Conditional recall divides them by all known late orders. Logistic selected 912 known and 248 unknown outcomes, giving conditional precision of 40 / 912 = 4.39%. Unknown outcomes are not counted as on time. Constant scores use deterministic ID tie breaking, so their queue result is one ordering of tied orders.

Logistic regression leads on observed yield and known-outcome average precision. The constant prior has the lowest Brier score, so probability quality needs further examination. Logistic is the provisional candidate for further validation. Missing outcomes can bias conditional metrics, and the results do not establish the effect of reviewing an order. Repeated use of validation can also overfit selection.

## Reproduce

From the repository root in PowerShell:

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m dastak.full_queue_benchmark --daily-capacity 20
```

The default writes to a new timestamped directory under `artifacts/full_queue/`. Use `--output-dir` for another new directory. The recorded run is in [the tabular report](experiments/full_queue_025/index.html), [CSV](experiments/full_queue_025/comparison.csv) and [JSON](experiments/full_queue_025/comparison.json). The JSON records parameters and versions. Runtime varies by machine.


<a id="calibration_analysis"></a>

## Validation calibration and error analysis


## Method

Fit the fixed logistic pipeline and constant prior on the 60,442 valid mature training orders. Score all 13,844 April–May validation approvals. Compute probability errors only for the 11,180 valid deliveries observed before 2018-06-01. Select up to 20 reviews per day across all approvals before slicing. No calibration model was fitted and no test outcomes were queried.

## Findings

Logistic's mean predicted risk on known outcomes was 6.27%, compared with a 2.49% observed late rate. The constant prior predicted 5.97%. Logistic Brier score was 0.02575 and the constant score was 0.02546. Both overpredicted on this selected population. A Brier score combines several aspects of probability quality and is influenced by the low event rate.

At a 0.5 threshold, logistic found zero known late orders and missed all 278. Daily ranking found 40 known late orders in 1,160 reviews. A fixed threshold and a capacity-based queue answer different questions.

April had 238 known late orders among 6,549 known outcomes, with 96.62% outcome coverage. May had 40 among 4,631, with 65.54% coverage. The queue selected 29 and 11 known late orders respectively. The differing coverage makes the monthly rates difficult to compare. In the 22+ promised-lead-day slice, 7 of 132 known late orders were selected. In the 8–14 day slice, 11 of 41 were selected. The 0–7 day slice contains only three known late orders, so its 100% recall is unstable.

The largest logistic probability bin contains 10,118 known outcomes with mean risk 6.24% and late rate 2.61%. Higher-risk bins are sparse. See [the tabular report](experiments/calibration_026/index.html), [bin counts](experiments/calibration_026/probability_bins.csv) and [error slices](experiments/calibration_026/error_slices.csv).

## Interpretation

Keep logistic as a provisional ranking candidate. Its probabilities should not be presented as reliable estimates for all approvals. Missing outcomes and cutoff-based selection can bias the apparent calibration. A calibrator fitted and assessed on the same validation outcomes would give an optimistic assessment. Consider a separate chronological calibration window if reliable probabilities become essential. The available validation period has already been used for selection.

## Reproduce

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m dastak.calibration_analysis
```

The default writes to a new timestamped directory under `artifacts/calibration/`. Use `--output-dir` to choose a new directory. The recorded report includes the run metadata and aggregate tables.
