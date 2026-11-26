-- RFM segmentation. Snapshot date = 2011-12-10, the day after the last sale in the data.
-- Recency  = days since the customer's last order
-- Frequency = number of distinct orders
-- Monetary  = total spend
-- Each is scored 1 (worst) to 5 (best) in equal-sized groups (quintiles).
WITH base AS (
    SELECT
        CustomerID,
        CAST(julianday('2011-12-10') - julianday(MAX(InvoiceDate)) AS INTEGER) AS recency_days,
        COUNT(DISTINCT Invoice)                                               AS frequency,
        ROUND(SUM(Revenue), 2)                                                AS monetary
    FROM sales
    WHERE CustomerID IS NOT NULL
    GROUP BY CustomerID
),
scored AS (
    SELECT *,
        NTILE(5) OVER (ORDER BY recency_days DESC, CustomerID) AS r_score,   -- most recent = 5
        NTILE(5) OVER (ORDER BY frequency ASC, CustomerID)     AS f_score,   -- most orders = 5
        NTILE(5) OVER (ORDER BY monetary ASC, CustomerID)      AS m_score    -- most spend = 5
    FROM base
)
SELECT *,
    CASE
        WHEN r_score >= 4 AND f_score >= 4 THEN 'Champions'
        WHEN r_score = 3  AND f_score >= 4 THEN 'Loyal'
        WHEN r_score >= 4 AND f_score >= 2 THEN 'Potential Loyalists'
        WHEN r_score >= 4 AND f_score = 1  THEN 'New'
        WHEN r_score = 3                   THEN 'Need Attention'
        WHEN r_score = 1  AND f_score = 5  THEN 'Cannot Lose Them'
        WHEN r_score <= 2 AND f_score >= 3 THEN 'At Risk'
        WHEN r_score = 2                   THEN 'Hibernating'
        ELSE 'Lost'
    END AS segment
FROM scored
ORDER BY monetary DESC;
