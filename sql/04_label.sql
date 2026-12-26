-- Outcome labels only. Never include this view's label in prediction features.
-- Source timestamps have no timezone; compare their calendar dates as stored.
BEGIN;

CREATE VIEW dastak.order_labels AS
SELECT
    order_id,
    CASE
        WHEN order_status = 'delivered'
             AND order_delivered_customer_date IS NOT NULL
             AND order_estimated_delivery_date IS NOT NULL
        THEN (order_delivered_customer_date::date > order_estimated_delivery_date::date)::integer
        ELSE NULL
    END AS late
FROM dastak.orders;

COMMIT;
