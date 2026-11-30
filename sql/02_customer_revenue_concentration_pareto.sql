-- ====================================================================
-- Query 2: Customer Revenue Concentration & Pareto Principle (80/20 Rule)
-- Objective: Rank customers by total spend, compute running cumulative 
--            revenue, and categorize them into spending deciles (NTILE(10)).
-- Business Context: Identifies revenue exposure risk. If high-decile 
--                   customers churn, revenue impact is catastrophic.
-- ====================================================================

WITH customer_spending AS (
    SELECT 
        customer_id,
        COUNT(DISTINCT invoice) AS total_orders,
        ROUND(SUM(line_total), 2) AS total_spend
    FROM raw_transactions
    WHERE is_cancellation = 0
      AND quantity > 0
      AND price > 0
      AND customer_id IS NOT NULL
    GROUP BY customer_id
),
customer_deciles AS (
    SELECT 
        customer_id,
        total_orders,
        total_spend,
        NTILE(10) OVER (ORDER BY total_spend DESC) AS spend_decile
    FROM customer_spending
)
SELECT 
    spend_decile,
    COUNT(customer_id) AS customer_count,
    ROUND(SUM(total_spend), 2) AS decile_revenue,
    ROUND(AVG(total_spend), 2) AS avg_spend_per_customer,
    ROUND(AVG(total_orders), 1) AS avg_orders,
    ROUND(SUM(total_spend) * 100.0 / (SELECT SUM(total_spend) FROM customer_spending), 2) AS pct_of_total_revenue
FROM customer_deciles
GROUP BY spend_decile
ORDER BY spend_decile ASC;
