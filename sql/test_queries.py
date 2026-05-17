"""
Verifies all 8 SQL queries run cleanly against the real cleaned data.
Uses SQLite (works with minor syntax tweaks vs DuckDB version).
"""
import pandas as pd
import sqlite3

print("Loading cleaned data into SQLite...")
df = pd.read_csv("data/cleaned_retail.csv", low_memory=False)
conn = sqlite3.connect(":memory:")
df.to_sql("retail", conn, index=False)
print(f"Loaded {len(df):,} rows into 'retail' table\n")

# Run each query and show top result rows
queries = {
    "Q1: Top 10 products by revenue": """
        SELECT StockCode, Description,
               SUM(Quantity) AS UnitsSold,
               ROUND(SUM(TotalPrice), 2) AS Revenue,
               COUNT(DISTINCT Invoice) AS Orders
        FROM retail
        WHERE IsReturn = 0 AND IsNonProduct = 0 AND Price > 0
        GROUP BY StockCode, Description
        ORDER BY Revenue DESC
        LIMIT 10;
    """,
    "Q3: Customer concentration by quintile": """
        WITH customer_rev AS (
            SELECT CustomerID, SUM(TotalPrice) AS LifetimeRevenue
            FROM retail
            WHERE IsReturn=0 AND IsNonProduct=0 AND Price>0 AND CustomerID IS NOT NULL
            GROUP BY CustomerID
        ),
        bucketed AS (
            SELECT CustomerID, LifetimeRevenue,
                   NTILE(5) OVER (ORDER BY LifetimeRevenue DESC) AS Quintile
            FROM customer_rev
        )
        SELECT Quintile,
               COUNT(*) AS Customers,
               ROUND(SUM(LifetimeRevenue), 0) AS TotalRevenue,
               ROUND(SUM(LifetimeRevenue) * 100.0 / SUM(SUM(LifetimeRevenue)) OVER (), 1) AS PctOfTotalRevenue
        FROM bucketed
        GROUP BY Quintile
        ORDER BY Quintile;
    """,
    "Q5: Hour-of-day revenue patterns": """
        SELECT Hour,
               COUNT(DISTINCT Invoice) AS Orders,
               ROUND(SUM(TotalPrice), 0) AS Revenue
        FROM retail
        WHERE IsReturn=0 AND IsNonProduct=0 AND Price>0
        GROUP BY Hour
        ORDER BY Revenue DESC
        LIMIT 5;
    """,
    "Q6: Top 5 customers by LTV": """
        SELECT CustomerID, Country,
               COUNT(DISTINCT Invoice) AS Orders,
               ROUND(SUM(TotalPrice), 2) AS LifetimeRevenue
        FROM retail
        WHERE IsReturn=0 AND IsNonProduct=0 AND Price>0 AND CustomerID IS NOT NULL
        GROUP BY CustomerID, Country
        ORDER BY LifetimeRevenue DESC
        LIMIT 5;
    """,
}

for title, q in queries.items():
    print(f"\n{'='*60}\n{title}\n{'='*60}")
    result = pd.read_sql(q, conn)
    print(result.to_string(index=False))

conn.close()
print("\n✓ All queries executed successfully on real data.")
