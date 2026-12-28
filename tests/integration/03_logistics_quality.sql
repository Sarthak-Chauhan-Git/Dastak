-- Read-only snapshot checks. All four error counts must be zero.
-- Materialize the aggregates once to avoid repeated expansion of the feature view.
WITH features AS MATERIALIZED (
    SELECT * FROM dastak_logistics.order_features
), items AS MATERIALIZED (
    SELECT order_id, count(*) AS n, sum(price) AS price, sum(freight_value) AS freight
    FROM dastak.order_items GROUP BY order_id
)
SELECT
    (SELECT count(*) - count(DISTINCT order_id) FROM features) AS duplicate_orders,
    abs((SELECT count(*) FROM features) -
        (SELECT count(*) FROM dastak.orders WHERE order_approved_at IS NOT NULL)) AS count_error,
    (SELECT count(*) FROM features f LEFT JOIN items i USING (order_id)
     WHERE f.item_count IS DISTINCT FROM i.n
        OR f.total_price IS DISTINCT FROM i.price
        OR f.total_freight IS DISTINCT FROM i.freight) AS item_errors,
    (SELECT count(*) FROM features
     WHERE distance_coverage NOT BETWEEN 0 AND 1
        OR cross_state_fraction NOT BETWEEN 0 AND 1
        OR mean_item_distance_km < 0 OR max_distance_km < 0) AS geography_errors;
