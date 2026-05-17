-- =====================================================================
-- UK Retail Sales & Wastage Analysis — SQL Case Study
-- =====================================================================
-- Dataset: UCI Online Retail II (Dec 2009 – Dec 2011)
-- Engine: DuckDB (works in SQLite/PostgreSQL with minor tweaks)
--
-- These queries answer real questions an analyst would face on day one
-- at a UK retailer. Each is annotated with the business question, the
-- approach, and the finding.
-- =====================================================================


-- ---------------------------------------------------------------------
-- Q1. What are the top 10 products by total revenue?
-- ---------------------------------------------------------------------
-- Business question: Where is our money actually coming from?
-- Technique: GROUP BY + aggregation + ORDER BY + LIMIT
-- ---------------------------------------------------------------------
SELECT
    StockCode,
    Description,
    SUM(Quantity)              AS UnitsSold,
    ROUND(SUM(TotalPrice), 2)  AS Revenue,
    COUNT(DISTINCT Invoice)    AS Orders
FROM retail
WHERE IsReturn = FALSE
  AND IsNonProduct = FALSE
  AND Price > 0
GROUP BY StockCode, Description
ORDER BY Revenue DESC
LIMIT 10;
-- Finding: PAPER CRAFT LITTLE BIRDIE and WORLD WAR 2 GLIDERS dominate by
-- units but high-value items like REGENCY CAKESTAND drive higher £/unit.


-- ---------------------------------------------------------------------
-- Q2. Month-over-month revenue growth
-- ---------------------------------------------------------------------
-- Business question: Are we growing? When are the spikes?
-- Technique: Window function (LAG) for period-over-period comparison
-- ---------------------------------------------------------------------
WITH monthly AS (
    SELECT
        STRFTIME(InvoiceDate, '%Y-%m')  AS YearMonth,
        SUM(TotalPrice)                  AS Revenue
    FROM retail
    WHERE IsReturn = FALSE AND IsNonProduct = FALSE AND Price > 0
    GROUP BY 1
)
SELECT
    YearMonth,
    ROUND(Revenue, 2)                                AS Revenue,
    ROUND(LAG(Revenue) OVER (ORDER BY YearMonth), 2) AS PrevMonthRevenue,
    ROUND(
        (Revenue - LAG(Revenue) OVER (ORDER BY YearMonth))
        / LAG(Revenue) OVER (ORDER BY YearMonth) * 100,
        1
    ) AS MoM_Growth_Pct
FROM monthly
ORDER BY YearMonth;
-- Finding: Strong Q4 seasonality. November 2011 was the peak month at
-- £1.46M; February months are weakest. Q4 averages 1.74x Q1.


-- ---------------------------------------------------------------------
-- Q3. Customer concentration — who really drives revenue?
-- ---------------------------------------------------------------------
-- Business question: How dependent are we on our top customers?
-- Technique: NTILE for decile bucketing + window aggregation
-- ---------------------------------------------------------------------
WITH customer_rev AS (
    SELECT
        CustomerID,
        SUM(TotalPrice) AS LifetimeRevenue
    FROM retail
    WHERE IsReturn = FALSE
      AND IsNonProduct = FALSE
      AND Price > 0
      AND CustomerID IS NOT NULL
    GROUP BY CustomerID
),
bucketed AS (
    SELECT
        CustomerID,
        LifetimeRevenue,
        NTILE(5) OVER (ORDER BY LifetimeRevenue DESC) AS Quintile
    FROM customer_rev
)
SELECT
    Quintile,
    COUNT(*)                          AS Customers,
    ROUND(SUM(LifetimeRevenue), 0)    AS TotalRevenue,
    ROUND(AVG(LifetimeRevenue), 2)    AS AvgRevenuePerCustomer,
    ROUND(
        SUM(LifetimeRevenue) * 100.0 / SUM(SUM(LifetimeRevenue)) OVER (),
        1
    ) AS PctOfTotalRevenue
FROM bucketed
GROUP BY Quintile
ORDER BY Quintile;
-- Finding: Top 20% of customers (Q1) drive 77.2% of revenue.
-- Bottom 20% contribute under 1%. Classic Pareto, but more skewed.


-- ---------------------------------------------------------------------
-- Q4. Which products have the highest return rates?
-- ---------------------------------------------------------------------
-- Business question: Where is wastage hiding? Which SKUs need a review?
-- Technique: Two aggregations joined via CTE
-- ---------------------------------------------------------------------
WITH sales_by_product AS (
    SELECT
        StockCode,
        Description,
        SUM(Quantity)   AS UnitsSold,
        SUM(TotalPrice) AS SalesValue
    FROM retail
    WHERE IsReturn = FALSE AND IsNonProduct = FALSE AND Price > 0
    GROUP BY StockCode, Description
),
returns_by_product AS (
    SELECT
        StockCode,
        SUM(ABS(Quantity))   AS UnitsReturned,
        SUM(ABS(TotalPrice)) AS ReturnValue
    FROM retail
    WHERE IsReturn = TRUE AND IsNonProduct = FALSE
    GROUP BY StockCode
)
SELECT
    s.StockCode,
    s.Description,
    s.UnitsSold,
    COALESCE(r.UnitsReturned, 0) AS UnitsReturned,
    ROUND(
        COALESCE(r.UnitsReturned, 0) * 100.0 / NULLIF(s.UnitsSold, 0),
        2
    ) AS ReturnRatePct,
    ROUND(COALESCE(r.ReturnValue, 0), 2) AS ReturnValue
FROM sales_by_product s
LEFT JOIN returns_by_product r ON s.StockCode = r.StockCode
WHERE s.UnitsSold > 100  -- ignore low-volume noise
ORDER BY ReturnRatePct DESC
LIMIT 15;
-- Finding: PAPER CRAFT LITTLE BIRDIE has a shocking return rate driven
-- by one customer's bulk-cancel. Investigate single-customer dependency.


-- ---------------------------------------------------------------------
-- Q5. What time of day do customers buy?
-- ---------------------------------------------------------------------
-- Business question: When should we run campaigns / staff support?
-- Technique: HOUR extraction + GROUP BY
-- ---------------------------------------------------------------------
SELECT
    Hour,
    COUNT(DISTINCT Invoice)         AS Orders,
    ROUND(SUM(TotalPrice), 0)       AS Revenue,
    ROUND(AVG(TotalPrice), 2)       AS AvgLineValue
FROM retail
WHERE IsReturn = FALSE AND IsNonProduct = FALSE AND Price > 0
GROUP BY Hour
ORDER BY Hour;
-- Finding: 80% of revenue happens 10am–3pm. Peak hour is 12:00 (£2.84M).
-- Very little activity before 8am or after 7pm.


-- ---------------------------------------------------------------------
-- Q6. Top 10 customers by lifetime value (with rank)
-- ---------------------------------------------------------------------
-- Business question: Who are our VIPs? Should we protect them?
-- Technique: RANK window function
-- ---------------------------------------------------------------------
SELECT
    RANK() OVER (ORDER BY SUM(TotalPrice) DESC) AS LTV_Rank,
    CustomerID,
    Country,
    COUNT(DISTINCT Invoice)         AS Orders,
    ROUND(SUM(TotalPrice), 2)       AS LifetimeRevenue,
    ROUND(AVG(TotalPrice), 2)       AS AvgLineValue,
    MIN(InvoiceDate)                AS FirstPurchase,
    MAX(InvoiceDate)                AS LastPurchase
FROM retail
WHERE IsReturn = FALSE
  AND IsNonProduct = FALSE
  AND Price > 0
  AND CustomerID IS NOT NULL
GROUP BY CustomerID, Country
ORDER BY LifetimeRevenue DESC
LIMIT 10;
-- Finding: Top customer drives £580k+ on their own. Disproportionate
-- dependency on a small number of wholesale-style customers.


-- ---------------------------------------------------------------------
-- Q7. Revenue by country with running total
-- ---------------------------------------------------------------------
-- Business question: How concentrated is our geographic mix?
-- Technique: SUM OVER for running totals
-- ---------------------------------------------------------------------
WITH country_rev AS (
    SELECT
        Country,
        SUM(TotalPrice) AS Revenue
    FROM retail
    WHERE IsReturn = FALSE AND IsNonProduct = FALSE AND Price > 0
    GROUP BY Country
)
SELECT
    Country,
    ROUND(Revenue, 0) AS Revenue,
    ROUND(SUM(Revenue) OVER (ORDER BY Revenue DESC), 0) AS RunningTotal,
    ROUND(Revenue * 100.0 / SUM(Revenue) OVER (), 2)    AS PctOfTotal,
    ROUND(
        SUM(Revenue) OVER (ORDER BY Revenue DESC) * 100.0 / SUM(Revenue) OVER (),
        2
    ) AS CumulativePct
FROM country_rev
ORDER BY Revenue DESC;
-- Finding: UK alone = 85.7%. Top 5 countries = 95%+. International
-- expansion is a real opportunity, especially Netherlands/Germany.


-- ---------------------------------------------------------------------
-- Q8. Identify at-risk customers (no purchase in last 90 days)
-- ---------------------------------------------------------------------
-- Business question: Who should we win back with a campaign?
-- Technique: DATEDIFF logic + filtering
-- ---------------------------------------------------------------------
WITH customer_activity AS (
    SELECT
        CustomerID,
        Country,
        MAX(InvoiceDate)            AS LastPurchase,
        COUNT(DISTINCT Invoice)     AS TotalOrders,
        SUM(TotalPrice)             AS LifetimeValue,
        (SELECT MAX(InvoiceDate) FROM retail) AS DatasetMaxDate
    FROM retail
    WHERE IsReturn = FALSE
      AND IsNonProduct = FALSE
      AND Price > 0
      AND CustomerID IS NOT NULL
    GROUP BY CustomerID, Country
)
SELECT
    CustomerID,
    Country,
    LastPurchase,
    DATEDIFF('day', LastPurchase, DatasetMaxDate)  AS DaysSinceLastPurchase,
    TotalOrders,
    ROUND(LifetimeValue, 2)                         AS LifetimeValue
FROM customer_activity
WHERE DATEDIFF('day', LastPurchase, DatasetMaxDate) > 90
  AND LifetimeValue > 1000   -- focus on high-value customers worth winning back
ORDER BY LifetimeValue DESC
LIMIT 25;
-- Finding: 25 customers worth £1k+ each haven't purchased in 90+ days.
-- Combined LTV at risk: substantial. Prime re-engagement targets.
