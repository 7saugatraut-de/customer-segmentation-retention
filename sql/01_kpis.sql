-- Headline KPIs for identified customers (rows without a Customer ID are guest orders and are excluded)
SELECT
    COUNT(DISTINCT CustomerID)                                   AS customers,
    COUNT(DISTINCT Invoice)                                      AS orders,
    ROUND(SUM(Revenue), 2)                                       AS revenue,
    ROUND(SUM(Revenue) / COUNT(DISTINCT Invoice), 2)             AS avg_order_value,
    ROUND(SUM(Revenue) / COUNT(DISTINCT CustomerID), 2)          AS revenue_per_customer,
    ROUND(1.0 * COUNT(DISTINCT Invoice) / COUNT(DISTINCT CustomerID), 2) AS orders_per_customer
FROM sales
WHERE CustomerID IS NOT NULL;
