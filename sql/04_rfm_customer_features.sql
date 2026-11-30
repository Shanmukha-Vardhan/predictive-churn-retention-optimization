-- ====================================================================
-- Query 4: Analytical Base Table (ABT) for RFM & Churn Modeling
-- Split Design:
--   Cutoff Date: 2011-09-01
--   Observation Window: Dec 1, 2009 to Aug 31, 2011 (Features calculated here)
--   Prediction Window: Sept 1, 2011 to Dec 9, 2011 (Target Label: Churn = 1/0)
-- ====================================================================

WITH observation_features AS (
    SELECT 
        customer_id,
        country,
        -- Recency: Days between last order in observation window and cutoff (2011-09-01)
        CAST(julianday('2011-09-01') - julianday(MAX(invoice_date)) AS INTEGER) AS recency_days,
        -- Frequency: Distinct purchase orders
        COUNT(DISTINCT invoice) AS frequency,
        -- Monetary: Total spend
        ROUND(SUM(line_total), 2) AS monetary_total,
        -- Units sold
        SUM(quantity) AS total_units,
        -- Average Order Value
        ROUND(SUM(line_total) * 1.0 / COUNT(DISTINCT invoice), 2) AS aov,
        -- Average items per invoice
        ROUND(SUM(quantity) * 1.0 / COUNT(DISTINCT invoice), 1) AS avg_items_per_order,
        -- Customer Lifespan in observation window (days between first and last order)
        CAST(julianday(MAX(invoice_date)) - julianday(MIN(invoice_date)) AS INTEGER) AS lifespan_days,
        -- Distinct active months
        COUNT(DISTINCT strftime('%Y-%m', invoice_date)) AS active_months_count
    FROM raw_transactions
    WHERE invoice_date < '2011-09-01'
      AND is_cancellation = 0
      AND quantity > 0
      AND price > 0
      AND customer_id IS NOT NULL
    GROUP BY customer_id
),
returns_metrics AS (
    -- Return behavior in observation window
    SELECT 
        customer_id,
        COUNT(DISTINCT invoice) AS cancellation_count,
        ABS(SUM(quantity)) AS total_returned_units,
        ROUND(ABS(SUM(line_total)), 2) AS total_refunded_amount
    FROM raw_transactions
    WHERE invoice_date < '2011-09-01'
      AND is_cancellation = 1
      AND customer_id IS NOT NULL
    GROUP BY customer_id
),
target_label AS (
    -- Prediction window: Did the customer purchase between 2011-09-01 and 2011-12-09?
    SELECT 
        customer_id,
        COUNT(DISTINCT invoice) AS future_orders_count
    FROM raw_transactions
    WHERE invoice_date >= '2011-09-01'
      AND is_cancellation = 0
      AND quantity > 0
      AND customer_id IS NOT NULL
    GROUP BY customer_id
)
SELECT 
    f.customer_id,
    f.country,
    CASE WHEN f.country = 'United Kingdom' THEN 1 ELSE 0 END AS is_uk,
    f.recency_days,
    f.frequency,
    f.monetary_total,
    f.total_units,
    f.aov,
    f.avg_items_per_order,
    f.lifespan_days,
    f.active_months_count,
    COALESCE(r.cancellation_count, 0) AS cancellation_count,
    COALESCE(r.total_returned_units, 0) AS total_returned_units,
    COALESCE(r.total_refunded_amount, 0.0) AS total_refunded_amount,
    -- Churn target: 1 if ZERO purchases in the future window, 0 if purchased
    CASE WHEN COALESCE(t.future_orders_count, 0) = 0 THEN 1 ELSE 0 END AS churn
FROM observation_features f
LEFT JOIN returns_metrics r ON f.customer_id = r.customer_id
LEFT JOIN target_label t ON f.customer_id = t.customer_id
WHERE f.monetary_total > 0;
