-- ====================================================================
-- Query 3: Customer Cohort Retention Analysis
-- Objective: Track monthly customer retention curves by acquisition cohort.
-- Methodology:
--   1. Find each customer's FIRST purchase month (Cohort Month).
--   2. Map all subsequent purchase months (Activity Month).
--   3. Calculate Cohort Index = Months elapsed since first purchase (0, 1, 2, ...).
--   4. Aggregate active customers per cohort and cohort index.
-- ====================================================================

WITH customer_first_purchase AS (
    -- Step 1: Identify acquisition month for each customer
    SELECT 
        customer_id,
        MIN(invoice_date) AS first_purchase_date,
        strftime('%Y-%m', MIN(invoice_date)) AS cohort_month
    FROM raw_transactions
    WHERE is_cancellation = 0
      AND quantity > 0
      AND price > 0
      AND customer_id IS NOT NULL
    GROUP BY customer_id
),
customer_activities AS (
    -- Step 2: Extract distinct active months for each customer
    SELECT DISTINCT
        customer_id,
        strftime('%Y-%m', invoice_date) AS activity_month
    FROM raw_transactions
    WHERE is_cancellation = 0
      AND quantity > 0
      AND price > 0
      AND customer_id IS NOT NULL
),
cohort_index_calc AS (
    -- Step 3: Compute month difference (Cohort Index)
    -- Formula: (Activity Year - Cohort Year) * 12 + (Activity Month - Cohort Month)
    SELECT 
        a.customer_id,
        c.cohort_month,
        a.activity_month,
        (CAST(substr(a.activity_month, 1, 4) AS INTEGER) - CAST(substr(c.cohort_month, 1, 4) AS INTEGER)) * 12 +
        (CAST(substr(a.activity_month, 6, 2) AS INTEGER) - CAST(substr(c.cohort_month, 6, 2) AS INTEGER)) AS cohort_index
    FROM customer_activities a
    JOIN customer_first_purchase c ON a.customer_id = c.customer_id
),
cohort_sizes AS (
    -- Step 4: Size of each acquisition cohort at Month 0
    SELECT 
        cohort_month,
        COUNT(DISTINCT customer_id) AS cohort_size
    FROM customer_first_purchase
    GROUP BY cohort_month
)
-- Step 5: Final cohort retention summary with retention percentages
SELECT 
    ci.cohort_month,
    cs.cohort_size AS m0_customers,
    COUNT(DISTINCT CASE WHEN ci.cohort_index = 0 THEN ci.customer_id END) AS m0,
    COUNT(DISTINCT CASE WHEN ci.cohort_index = 1 THEN ci.customer_id END) AS m1,
    COUNT(DISTINCT CASE WHEN ci.cohort_index = 2 THEN ci.customer_id END) AS m2,
    COUNT(DISTINCT CASE WHEN ci.cohort_index = 3 THEN ci.customer_id END) AS m3,
    COUNT(DISTINCT CASE WHEN ci.cohort_index = 6 THEN ci.customer_id END) AS m6,
    COUNT(DISTINCT CASE WHEN ci.cohort_index = 12 THEN ci.customer_id END) AS m12,
    ROUND(COUNT(DISTINCT CASE WHEN ci.cohort_index = 1 THEN ci.customer_id END) * 100.0 / cs.cohort_size, 1) AS m1_retention_pct,
    ROUND(COUNT(DISTINCT CASE WHEN ci.cohort_index = 3 THEN ci.customer_id END) * 100.0 / cs.cohort_size, 1) AS m3_retention_pct,
    ROUND(COUNT(DISTINCT CASE WHEN ci.cohort_index = 6 THEN ci.customer_id END) * 100.0 / cs.cohort_size, 1) AS m6_retention_pct,
    ROUND(COUNT(DISTINCT CASE WHEN ci.cohort_index = 12 THEN ci.customer_id END) * 100.0 / cs.cohort_size, 1) AS m12_retention_pct
FROM cohort_index_calc ci
JOIN cohort_sizes cs ON ci.cohort_month = cs.cohort_month
GROUP BY ci.cohort_month
ORDER BY ci.cohort_month ASC;
