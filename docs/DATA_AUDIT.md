# Local Olist data audit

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
