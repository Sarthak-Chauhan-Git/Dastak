-- Run in an isolated schema after 01_schema.sql, 04_label.sql and
-- 06_cohorts.sql. Roll back all test data and schema changes afterward.
INSERT INTO dastak.orders (
    order_id, customer_id, order_status, order_purchase_timestamp,
    order_approved_at, order_delivered_customer_date, order_estimated_delivery_date
) VALUES
    ('T1', 'c', 'delivered', '2018-03-01', '2018-03-01', '2018-03-05', '2018-03-04'),
    ('T2', 'c', 'delivered', '2018-03-20', '2018-03-20', '2018-04-01', '2018-03-30'),
    ('T3', 'c', 'shipped', '2018-03-10', '2018-03-10', NULL, '2018-03-15'),
    ('V1', 'c', 'delivered', '2018-04-01', '2018-04-01', '2018-04-05', '2018-04-06'),
    ('V2', 'c', 'delivered', '2018-05-01', '2018-05-01', '2018-06-01', '2018-05-30'),
    ('X', 'c', 'delivered', '2018-06-01', '2018-06-01', '2018-06-05', '2018-06-04'),
    ('N', 'c', 'approved', '2018-03-01', NULL, NULL, NULL);

DO $$
BEGIN
    IF EXISTS (
        WITH expected(order_id, cohort, development_late) AS (
            VALUES ('T1', 'train', 1), ('T2', 'train', NULL::integer),
                   ('T3', 'train', NULL::integer), ('V1', 'validation', 0),
                   ('V2', 'validation', NULL::integer), ('X', 'test', NULL::integer)
        )
        SELECT 1 FROM expected AS e
        FULL JOIN dastak.order_cohorts AS c USING (order_id)
        WHERE e.order_id IS NULL OR c.order_id IS NULL
           OR e.cohort IS DISTINCT FROM c.cohort
           OR e.development_late IS DISTINCT FROM c.development_late
    ) OR (SELECT count(*) FROM dastak.order_cohorts) <> 6 THEN
        RAISE EXCEPTION 'Chronological cohort or maturity mismatch';
    END IF;
END;
$$;
