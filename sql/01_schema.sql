-- Initial PostgreSQL schema for Olist orders and items.
-- Review before running in a dedicated development database.
-- Existing tables cause an error. This script does not replace them.
BEGIN;

CREATE SCHEMA IF NOT EXISTS dastak;

CREATE TABLE dastak.orders (
    order_id text PRIMARY KEY,
    customer_id text NOT NULL,
    order_status text NOT NULL,
    order_purchase_timestamp timestamp without time zone NOT NULL,
    order_approved_at timestamp without time zone,
    order_delivered_carrier_date timestamp without time zone,
    order_delivered_customer_date timestamp without time zone,
    order_estimated_delivery_date timestamp without time zone
);

CREATE TABLE dastak.order_items (
    order_id text NOT NULL REFERENCES dastak.orders (order_id),
    order_item_id integer NOT NULL CHECK (order_item_id > 0),
    product_id text NOT NULL,
    seller_id text NOT NULL,
    shipping_limit_date timestamp without time zone,
    price numeric(12, 2) NOT NULL CHECK (price >= 0),
    freight_value numeric(12, 2) NOT NULL CHECK (freight_value >= 0),
    PRIMARY KEY (order_id, order_item_id)
);

-- customer_id, product_id and seller_id are retained for future dimension
-- tables. Add their foreign keys once those tables exist and are validated.
-- Source timestamps have no timezone offset; preserve them as supplied until
-- the dataset timezone assumption is documented.
COMMIT;
