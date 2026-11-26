-- Monthly cohort retention. A customer's cohort is the month of their first order.
-- For each cohort and each month after it, count how many of those customers ordered again.
WITH firsts AS (
    SELECT CustomerID, MIN(substr(InvoiceDate, 1, 7)) AS cohort
    FROM sales
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
),
activity AS (
    SELECT DISTINCT s.CustomerID, f.cohort, substr(s.InvoiceDate, 1, 7) AS month
    FROM sales s
    JOIN firsts f ON f.CustomerID = s.CustomerID
)
SELECT
    cohort,
    (CAST(substr(month, 1, 4) AS INTEGER) - CAST(substr(cohort, 1, 4) AS INTEGER)) * 12
      + (CAST(substr(month, 6, 2) AS INTEGER) - CAST(substr(cohort, 6, 2) AS INTEGER)) AS months_since_first,
    COUNT(DISTINCT CustomerID) AS customers
FROM activity
GROUP BY cohort, months_since_first
ORDER BY cohort, months_since_first;
