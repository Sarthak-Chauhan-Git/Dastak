-- Run after sql/01_schema.sql in an isolated schema and a transaction that
-- is rolled back. Replace the dastak schema qualifier with the test schema.
-- Synthetic rows only. Any failed assertion raises an exception.
INSERT INTO dastak.orders (
    order_id, customer_id, order_status, order_purchase_timestamp,
    order_approved_at, order_delivered_customer_date, order_estimated_delivery_date
) VALUES
    ('A', 'customer-A', 'delivered', '2025-01-01 09:00', '2025-01-01 10:00', '2025-01-05 18:00', '2025-01-05'),
    ('B', 'customer-B', 'delivered', '2025-01-01 09:00', '2025-01-01 10:00', '2025-01-06 11:00', '2025-01-05'),
    ('C', 'customer-C', 'shipped', '2025-01-01 09:00', '2025-01-01 10:00', NULL, '2025-01-05');

INSERT INTO dastak.order_items (
    order_id, order_item_id, product_id, seller_id, price, freight_value
) VALUES
    ('A', 1, 'product-1', 'seller-1', 40, 5),
    ('A', 2, 'product-2', 'seller-1', 60, 7),
    ('B', 1, 'product-1', 'seller-1', 29, 4),
    ('C', 1, 'product-2', 'seller-1', 15, 3);

DO $$
BEGIN
    IF (SELECT count(*) FROM dastak.orders) <> 3 OR
       (SELECT count(*) FROM dastak.order_items) <> 4 THEN
        RAISE EXCEPTION 'Unexpected fixture row counts';
    END IF;

    BEGIN
        INSERT INTO dastak.orders (order_id, customer_id, order_status, order_purchase_timestamp)
        VALUES ('A', 'duplicate', 'approved', '2025-01-01');
        RAISE EXCEPTION 'Duplicate order accepted';
    EXCEPTION WHEN unique_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO dastak.order_items VALUES ('A', 1, 'p', 's', NULL, 1, 1);
        RAISE EXCEPTION 'Duplicate item accepted';
    EXCEPTION WHEN unique_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO dastak.order_items VALUES ('missing', 1, 'p', 's', NULL, 1, 1);
        RAISE EXCEPTION 'Orphan item accepted';
    EXCEPTION WHEN foreign_key_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO dastak.order_items VALUES ('A', 3, 'p', 's', NULL, -1, 1);
        RAISE EXCEPTION 'Negative price accepted';
    EXCEPTION WHEN check_violation THEN NULL;
    END;

    BEGIN
        INSERT INTO dastak.order_items VALUES ('A', 0, 'p', 's', NULL, 1, 1);
        RAISE EXCEPTION 'Invalid item number accepted';
    EXCEPTION WHEN check_violation THEN NULL;
    END;
END;
$$;
