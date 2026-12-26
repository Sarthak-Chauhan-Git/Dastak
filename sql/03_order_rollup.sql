-- One row per order. Labels and post-approval fields are deliberately excluded.
-- Item availability at approval must be verified before using these as features.
-- A zero item_count means no item rows were recorded. Totals are then zero
-- by convention; check item_count before treating them as observed values.
BEGIN;

CREATE VIEW dastak.order_rollup AS
WITH item_totals AS (
    SELECT
        order_id,
        count(*) AS item_count,
        sum(price) AS total_price,
        sum(freight_value) AS total_freight
    FROM dastak.order_items
    GROUP BY order_id
)
SELECT
    orders.order_id,
    coalesce(item_totals.item_count, 0) AS item_count,
    coalesce(item_totals.total_price, 0) AS total_price,
    coalesce(item_totals.total_freight, 0) AS total_freight
FROM dastak.orders AS orders
LEFT JOIN item_totals ON orders.order_id = item_totals.order_id;

COMMIT;
