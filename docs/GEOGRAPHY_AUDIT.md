# Order composition and geography audit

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
