-- Revenue and customers by country (identified customers only)
SELECT
    Country,
    COUNT(DISTINCT CustomerID)                         AS customers,
    COUNT(DISTINCT Invoice)                            AS orders,
    ROUND(SUM(Revenue), 2)                             AS revenue,
    ROUND(SUM(Revenue) / COUNT(DISTINCT Invoice), 2)   AS avg_order_value
FROM sales
WHERE CustomerID IS NOT NULL
GROUP BY Country
ORDER BY revenue DESC;
