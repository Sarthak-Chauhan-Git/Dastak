-- Run after loading the snapshot tables, in the same transaction.
-- Each ZIP is represented by the median of its valid coordinate records.
CREATE TABLE dastak_logistics.zip_coordinates AS
SELECT geolocation_zip_code_prefix AS zip_prefix,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY geolocation_lat) AS latitude,
       percentile_cont(0.5) WITHIN GROUP (ORDER BY geolocation_lng) AS longitude,
       count(*) AS source_rows
FROM dastak_logistics.geolocation
WHERE geolocation_zip_code_prefix IS NOT NULL
  AND geolocation_lat BETWEEN -90 AND 90
  AND geolocation_lng BETWEEN -180 AND 180
GROUP BY geolocation_zip_code_prefix;
ALTER TABLE dastak_logistics.zip_coordinates ADD PRIMARY KEY (zip_prefix);

-- Candidate snapshot features. Seller assignment and product timing are unverified.
-- Distances are straight-line estimates between ZIP medians, not road distances.
CREATE VIEW dastak_logistics.order_features AS
WITH item_detail AS (
    SELECT i.order_id, i.seller_id, i.price, i.freight_value,
           p.product_weight_g,
           p.product_length_cm * p.product_height_cm * p.product_width_cm AS volume_cm3,
           coalesce(t.product_category_name_english, p.product_category_name) AS category,
           CASE WHEN s.seller_state IS NOT NULL AND c.customer_state IS NOT NULL
                THEN (s.seller_state <> c.customer_state)::integer END AS cross_state,
           CASE WHEN sz.latitude IS NOT NULL AND cz.latitude IS NOT NULL THEN
               12742.0 * asin(sqrt(least(1.0, greatest(0.0,
                   power(sin(radians(cz.latitude - sz.latitude) / 2), 2)
                   + cos(radians(sz.latitude)) * cos(radians(cz.latitude))
                     * power(sin(radians(cz.longitude - sz.longitude) / 2), 2)
               )))) END AS distance_km
    FROM dastak.order_items i
    JOIN dastak.orders o ON o.order_id = i.order_id
    LEFT JOIN dastak_logistics.customers c ON c.customer_id = o.customer_id
    LEFT JOIN dastak_logistics.sellers s ON s.seller_id = i.seller_id
    LEFT JOIN dastak_logistics.products p ON p.product_id = i.product_id
    LEFT JOIN dastak_logistics.category_translation t
        ON t.product_category_name = p.product_category_name
    LEFT JOIN dastak_logistics.zip_coordinates sz ON sz.zip_prefix = s.seller_zip_code_prefix
    LEFT JOIN dastak_logistics.zip_coordinates cz ON cz.zip_prefix = c.customer_zip_code_prefix
    WHERE o.order_approved_at IS NOT NULL
), totals AS (
    SELECT order_id, count(*) AS item_count, count(DISTINCT seller_id) AS seller_count,
           sum(price) AS total_price, sum(freight_value) AS total_freight,
           CASE WHEN count(product_weight_g) = count(*) THEN sum(product_weight_g) END AS total_weight_g,
           CASE WHEN count(volume_cm3) = count(*) THEN sum(volume_cm3) END AS total_volume_cm3,
           count(DISTINCT category) AS category_count,
           avg(distance_km) AS mean_item_distance_km, max(distance_km) AS max_distance_km,
           count(distance_km)::double precision / count(*) AS distance_coverage,
           avg(cross_state::double precision) AS cross_state_fraction
    FROM item_detail GROUP BY order_id
), primary_category AS (
    SELECT DISTINCT ON (order_id) order_id, category
    FROM item_detail WHERE category IS NOT NULL
    GROUP BY order_id, category
    ORDER BY order_id, count(*) DESC, category
)
SELECT o.order_id, o.order_purchase_timestamp, o.order_approved_at,
       o.order_estimated_delivery_date, c.customer_state,
       a.item_count, a.seller_count, a.total_price, a.total_freight,
       a.total_weight_g, a.total_volume_cm3, a.category_count,
       a.mean_item_distance_km, a.max_distance_km, a.distance_coverage,
       a.cross_state_fraction, pc.category AS primary_category
FROM dastak.orders o
LEFT JOIN dastak_logistics.customers c ON c.customer_id = o.customer_id
LEFT JOIN totals a ON a.order_id = o.order_id
LEFT JOIN primary_category pc ON pc.order_id = o.order_id
WHERE o.order_approved_at IS NOT NULL;
