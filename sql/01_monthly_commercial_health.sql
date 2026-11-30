-- ====================================================================
-- Query 1: Monthly Commercial Health & Revenue Run-Rate
-- Objective: Calculate Monthly Gross Revenue, Active Customers, 
--            Order Volume, and Average Order Value (AOV).
-- Business Context: Filters out cancellations and invalid price/qty records 
--                   to establish genuine baseline commercial performance.
-- ====================================================================

SELECT 
    strftime('%Y-%m', invoice_date) AS order_month,
    COUNT(DISTINCT invoice) AS total_orders,
    COUNT(DISTINCT customer_id) AS active_customers,
    ROUND(SUM(line_total), 2) AS monthly_revenue,
    ROUND(SUM(quantity), 0) AS total_units_sold,
    ROUND(SUM(line_total) * 1.0 / COUNT(DISTINCT invoice), 2) AS aov_order_value,
    ROUND(SUM(line_total) * 1.0 / COUNT(DISTINCT customer_id), 2) AS revenue_per_customer
FROM raw_transactions
WHERE is_cancellation = 0
  AND quantity > 0
  AND price > 0
  AND customer_id IS NOT NULL
GROUP BY order_month
ORDER BY order_month ASC;
