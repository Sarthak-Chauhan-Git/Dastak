"""Read mature development cohorts from the local PostgreSQL schema."""

import os
from urllib.parse import urlsplit

import pandas as pd
import psycopg
from dotenv import dotenv_values

CUTOFFS = {"train": pd.Timestamp("2018-04-01"), "validation": pd.Timestamp("2018-06-01")}

DEVELOPMENT_QUERY = """
SELECT o.order_id, o.order_approved_at, o.order_purchase_timestamp,
       o.order_estimated_delivery_date, o.order_delivered_customer_date, l.late,
       CASE WHEN o.order_approved_at < timestamp '2018-04-01'
            THEN 'train' ELSE 'validation' END AS cohort
FROM dastak.orders AS o
JOIN dastak.order_labels AS l USING (order_id)
WHERE o.order_approved_at < timestamp '2018-06-01'
  AND l.late IS NOT NULL
  AND ((o.order_approved_at < timestamp '2018-04-01'
        AND o.order_delivered_customer_date < timestamp '2018-04-01')
    OR (o.order_approved_at >= timestamp '2018-04-01'
        AND o.order_delivered_customer_date < timestamp '2018-06-01'))
ORDER BY o.order_approved_at, o.order_id
"""

# Keep every validation approval for queue simulation. Outcomes are exposed only
# when valid and observed before the validation cutoff.
FULL_QUEUE_QUERY = """
SELECT o.order_id, o.order_approved_at, o.order_purchase_timestamp,
       o.order_estimated_delivery_date,
       CASE WHEN o.order_approved_at < timestamp '2018-04-01'
            THEN 'train' ELSE 'validation' END AS cohort,
       CASE WHEN o.order_delivered_customer_date >= o.order_approved_at
                 AND o.order_delivered_customer_date <
                     CASE WHEN o.order_approved_at < timestamp '2018-04-01'
                          THEN timestamp '2018-04-01' ELSE timestamp '2018-06-01' END
            THEN l.late ELSE NULL END AS late
FROM dastak.orders AS o
JOIN dastak.order_labels AS l USING (order_id)
WHERE o.order_approved_at < timestamp '2018-06-01'
  AND (o.order_approved_at >= timestamp '2018-04-01'
       OR (l.late IS NOT NULL
           AND o.order_delivered_customer_date >= o.order_approved_at
           AND o.order_delivered_customer_date < timestamp '2018-04-01'))
ORDER BY o.order_approved_at, o.order_id
"""

TRAINING_QUERY = """
SELECT o.order_id, o.order_approved_at, o.order_purchase_timestamp,
       o.order_estimated_delivery_date, l.late
FROM dastak.orders AS o JOIN dastak.order_labels AS l USING (order_id)
WHERE o.order_approved_at < timestamp '2018-04-01'
  AND l.late IS NOT NULL
  AND o.order_delivered_customer_date >= o.order_approved_at
  AND o.order_delivered_customer_date < timestamp '2018-04-01'
ORDER BY o.order_approved_at, o.order_id
"""

HOLDOUT_QUERY = """
SELECT o.order_id, o.order_approved_at, o.order_purchase_timestamp,
       o.order_estimated_delivery_date,
       CASE WHEN o.order_delivered_customer_date >= o.order_approved_at
                 AND o.order_delivered_customer_date < timestamp '2018-10-01'
            THEN l.late ELSE NULL END AS late
FROM dastak.orders AS o JOIN dastak.order_labels AS l USING (order_id)
WHERE o.order_approved_at >= timestamp '2018-06-01'
  AND o.order_approved_at < timestamp '2018-10-01'
ORDER BY o.order_approved_at, o.order_id
"""


def _fetch_local_readonly(query):
    url = os.environ.get("DATABASE_URL") or dotenv_values(".env").get("DATABASE_URL", "")
    url = url.replace("postgresql+psycopg://", "postgresql://", 1)
    if urlsplit(url).hostname not in {"localhost", "127.0.0.1", "::1"}:
        raise ValueError("A local PostgreSQL connection is required")
    with psycopg.connect(url, connect_timeout=5) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '60s'")
        with conn.cursor() as cursor:
            cursor.execute(query)
            columns = [column.name for column in cursor.description]
            return pd.DataFrame(cursor.fetchall(), columns=columns)


def fetch_training_orders():
    """Read only valid mature training orders for the frozen model."""
    return _fetch_local_readonly(TRAINING_QUERY)


def fetch_final_holdout():
    """Read the final holdout only after the frozen artifact is verified."""
    return _fetch_local_readonly(HOLDOUT_QUERY)


def fetch_development_cohorts():
    """Return train and validation rows only. No test rows are queried."""
    return _fetch_local_readonly(DEVELOPMENT_QUERY)


def fetch_full_queue_development():
    """Read valid mature training labels and all validation approvals, excluding test."""
    return _fetch_local_readonly(FULL_QUEUE_QUERY)
