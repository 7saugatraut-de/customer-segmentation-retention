-- Monthly revenue, orders, active customers and first-time customers (identified customers only)
WITH firsts AS (
    SELECT CustomerID, MIN(substr(InvoiceDate, 1, 7)) AS first_month
    FROM sales
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
)
SELECT
    substr(s.InvoiceDate, 1, 7)                       AS month,
    ROUND(SUM(s.Revenue), 2)                          AS revenue,
    COUNT(DISTINCT s.Invoice)                         AS orders,
    COUNT(DISTINCT s.CustomerID)                      AS active_customers,
    COUNT(DISTINCT CASE WHEN f.first_month = substr(s.InvoiceDate, 1, 7)
                        THEN s.CustomerID END)        AS new_customers
FROM sales s
JOIN firsts f ON f.CustomerID = s.CustomerID
GROUP BY month
ORDER BY month;
