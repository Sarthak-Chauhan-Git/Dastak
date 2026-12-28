-- Additive snapshot tables. Run through dastak.data.load_logistics in one transaction.
CREATE SCHEMA dastak_logistics;

CREATE TABLE dastak_logistics.customers (
    customer_id text PRIMARY KEY,
    customer_unique_id text NOT NULL,
    customer_zip_code_prefix integer,
    customer_city text,
    customer_state text
);
CREATE TABLE dastak_logistics.sellers (
    seller_id text PRIMARY KEY,
    seller_zip_code_prefix integer,
    seller_city text,
    seller_state text
);
CREATE TABLE dastak_logistics.geolocation (
    geolocation_zip_code_prefix integer,
    geolocation_lat double precision,
    geolocation_lng double precision,
    geolocation_city text,
    geolocation_state text
);
CREATE TABLE dastak_logistics.products (
    product_id text PRIMARY KEY,
    product_category_name text,
    product_name_lenght double precision,
    product_description_lenght double precision,
    product_photos_qty double precision,
    product_weight_g double precision,
    product_length_cm double precision,
    product_height_cm double precision,
    product_width_cm double precision
);
CREATE TABLE dastak_logistics.category_translation (
    product_category_name text PRIMARY KEY,
    product_category_name_english text
);
CREATE TABLE dastak_logistics.source_manifest (
    filename text PRIMARY KEY,
    sha256 text NOT NULL,
    row_count bigint NOT NULL CHECK (row_count >= 0)
);
