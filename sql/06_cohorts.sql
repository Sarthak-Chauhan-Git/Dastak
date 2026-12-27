-- Approval-time cohorts for development and held-out evaluation.
-- The test label is deliberately withheld. Join order_labels only for final
-- evaluation after model selection and the observation cutoff are fixed.
BEGIN;

CREATE VIEW dastak.order_cohorts AS
SELECT
    o.order_id,
    o.order_approved_at,
    CASE
        WHEN o.order_approved_at < timestamp '2018-04-01' THEN 'train'
        WHEN o.order_approved_at < timestamp '2018-06-01' THEN 'validation'
        ELSE 'test'
    END AS cohort,
    CASE
        WHEN o.order_approved_at < timestamp '2018-04-01'
             AND o.order_delivered_customer_date < timestamp '2018-04-01'
        THEN l.late
        WHEN o.order_approved_at >= timestamp '2018-04-01'
             AND o.order_approved_at < timestamp '2018-06-01'
             AND o.order_delivered_customer_date < timestamp '2018-06-01'
        THEN l.late
        ELSE NULL
    END AS development_late
FROM dastak.orders AS o
JOIN dastak.order_labels AS l USING (order_id)
WHERE o.order_approved_at IS NOT NULL;

COMMIT;
