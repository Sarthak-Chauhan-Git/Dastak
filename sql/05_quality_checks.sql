-- Run after the schema, rollup and label views exist.
-- Fail on inconsistent results. Missing labels and items are reported below.
DO $$
BEGIN
    IF EXISTS (
        SELECT order_id FROM dastak.order_rollup
        GROUP BY order_id HAVING count(*) <> 1
    ) OR EXISTS (
        SELECT order_id FROM dastak.orders
        EXCEPT SELECT order_id FROM dastak.order_rollup
    ) OR EXISTS (
        SELECT order_id FROM dastak.order_rollup
        EXCEPT SELECT order_id FROM dastak.orders
    ) THEN
        RAISE EXCEPTION 'Rollup order grain mismatch';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM dastak.order_rollup AS r
        LEFT JOIN LATERAL (
            SELECT count(*) AS item_count, sum(price) AS total_price,
                   sum(freight_value) AS total_freight
            FROM dastak.order_items AS i
            WHERE i.order_id = r.order_id
        ) AS expected ON true
        WHERE r.item_count IS DISTINCT FROM expected.item_count
           OR r.total_price IS DISTINCT FROM coalesce(expected.total_price, 0)
           OR r.total_freight IS DISTINCT FROM coalesce(expected.total_freight, 0)
    ) THEN
        RAISE EXCEPTION 'Rollup item totals mismatch';
    END IF;

    IF EXISTS (
        SELECT order_id FROM dastak.order_labels
        GROUP BY order_id HAVING count(*) <> 1
    ) OR EXISTS (
        SELECT order_id FROM dastak.orders
        EXCEPT SELECT order_id FROM dastak.order_labels
    ) OR EXISTS (
        SELECT order_id FROM dastak.order_labels
        EXCEPT SELECT order_id FROM dastak.orders
    ) THEN
        RAISE EXCEPTION 'Label order grain mismatch';
    END IF;

    IF EXISTS (
        SELECT 1
        FROM dastak.orders AS o
        JOIN dastak.order_labels AS l USING (order_id)
        WHERE l.late IS DISTINCT FROM CASE
            WHEN o.order_status = 'delivered'
                 AND o.order_delivered_customer_date IS NOT NULL
                 AND o.order_estimated_delivery_date IS NOT NULL
            THEN (o.order_delivered_customer_date::date > o.order_estimated_delivery_date::date)::integer
            ELSE NULL
        END
    ) THEN
        RAISE EXCEPTION 'Delivery label mismatch';
    END IF;
END;
$$;

-- Coverage is descriptive. Unknown outcomes are expected in the full cohort.
SELECT
    count(*) AS orders,
    count(*) FILTER (WHERE o.order_approved_at IS NULL) AS missing_approval,
    count(*) FILTER (WHERE r.item_count = 0) AS orders_without_items,
    count(*) FILTER (WHERE l.late = 0) AS on_time,
    count(*) FILTER (WHERE l.late = 1) AS late,
    count(*) FILTER (WHERE l.late IS NULL) AS unknown_label
FROM dastak.orders AS o
JOIN dastak.order_rollup AS r USING (order_id)
JOIN dastak.order_labels AS l USING (order_id);
