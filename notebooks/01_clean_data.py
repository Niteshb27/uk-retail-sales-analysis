"""
UK Retail Sales & Wastage Analysis
=====================================
Step 1: Data Cleaning & EDA

Dataset: UCI Online Retail II (Kaggle)
Period: Dec 2009 - Dec 2011
Source: UK-based online gift retailer

What this script does:
1. Loads the raw 1M+ row dataset
2. Documents data quality issues
3. Separates returns from sales (for wastage analysis)
4. Adds analyst-friendly columns (TotalPrice, Month, Weekday, Hour, etc.)
5. Outputs three clean files for downstream SQL + Power BI work
"""

import pandas as pd
import numpy as np
from pathlib import Path

# ----------- 1. LOAD -----------
RAW_PATH = Path("data/online_retail_II.csv")
OUT_DIR = Path("data")

print("Loading raw data...")
df = pd.read_csv(RAW_PATH, encoding="ISO-8859-1", low_memory=False)
print(f"Loaded {len(df):,} rows")

# Standardise column names (the real file uses 'Customer ID' with space)
df.columns = ["Invoice", "StockCode", "Description", "Quantity",
              "InvoiceDate", "Price", "CustomerID", "Country"]

# ----------- 2. DATA QUALITY AUDIT -----------
print("\n--- Data Quality Audit ---")
print(f"Missing CustomerID: {df['CustomerID'].isna().sum():,} ({df['CustomerID'].isna().mean()*100:.1f}%)")
print(f"Missing Description: {df['Description'].isna().sum():,}")
print(f"Cancellations (Invoice starts with C): {df['Invoice'].astype(str).str.startswith('C').sum():,}")
print(f"Zero/negative Price rows: {(df['Price'] <= 0).sum():,}")
print(f"Quantity > 1000 (potential outliers): {(df['Quantity'] > 1000).sum():,}")

# ----------- 3. CLEAN -----------
print("\n--- Cleaning ---")

# Convert dates
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])

# Identify cancellations
df["IsCancellation"] = df["Invoice"].astype(str).str.startswith("C")

# Identify returns: cancellations OR negative quantity
df["IsReturn"] = df["IsCancellation"] | (df["Quantity"] < 0)

# Calculate line total (negative for returns, positive for sales)
df["TotalPrice"] = df["Quantity"] * df["Price"]

# Add time-based columns (gold for Power BI slicers)
df["Year"] = df["InvoiceDate"].dt.year
df["Month"] = df["InvoiceDate"].dt.month
df["MonthName"] = df["InvoiceDate"].dt.month_name()
df["YearMonth"] = df["InvoiceDate"].dt.to_period("M").astype(str)
df["Weekday"] = df["InvoiceDate"].dt.day_name()
df["WeekdayNum"] = df["InvoiceDate"].dt.weekday
df["Hour"] = df["InvoiceDate"].dt.hour
df["Date"] = df["InvoiceDate"].dt.date

# Region grouping
df["Region"] = np.where(df["Country"] == "United Kingdom", "UK",
              np.where(df["Country"].isin(["EIRE", "Germany", "France", "Netherlands",
                                            "Spain", "Belgium", "Switzerland",
                                            "Portugal", "Italy", "Norway", "Sweden",
                                            "Finland", "Denmark", "Austria", "Greece",
                                            "Poland", "Czech Republic", "Cyprus",
                                            "Malta", "Iceland", "Channel Islands",
                                            "Lithuania"]), "Europe (ex-UK)",
              "Rest of World"))

# Strip whitespace from text columns
df["Description"] = df["Description"].astype(str).str.strip()
df["Country"] = df["Country"].str.strip()

# Remove rows with non-product codes (POSTAGE, DOT, BANK CHARGES, ADJUST etc.)
NON_PRODUCT_CODES = ["POST", "D", "C2", "M", "BANK CHARGES", "PADS", "DOT",
                     "CRUK", "AMAZONFEE", "B"]
df["IsNonProduct"] = df["StockCode"].isin(NON_PRODUCT_CODES)

print(f"Total rows: {len(df):,}")
print(f"  - Sales transactions: {len(df[~df['IsReturn']]):,}")
print(f"  - Returns/cancellations: {df['IsReturn'].sum():,}")
print(f"  - Non-product adjustments: {df['IsNonProduct'].sum():,}")

# ----------- 4. KEY METRICS (sanity check) -----------
clean_sales = df[~df["IsReturn"] & ~df["IsNonProduct"] & (df["Price"] > 0)]
print("\n--- Key Metrics (sales only, products only) ---")
print(f"Total Revenue: £{clean_sales['TotalPrice'].sum():,.0f}")
print(f"Unique customers: {clean_sales['CustomerID'].nunique():,}")
print(f"Unique products: {clean_sales['StockCode'].nunique():,}")
print(f"Avg order value: £{clean_sales.groupby('Invoice')['TotalPrice'].sum().mean():.2f}")
print(f"Return rate: {df['IsReturn'].sum() / len(df) * 100:.1f}%")

# ----------- 5. SAVE CLEAN FILES -----------
print("\n--- Saving cleaned files ---")

# Master cleaned file (for Power BI)
df.to_csv(OUT_DIR / "cleaned_retail.csv", index=False)
print(f"Saved: cleaned_retail.csv ({len(df):,} rows)")

# Pre-aggregated tables for Power BI performance
monthly_summary = clean_sales.groupby("YearMonth").agg(
    Revenue=("TotalPrice", "sum"),
    Orders=("Invoice", "nunique"),
    Customers=("CustomerID", "nunique"),
    Units=("Quantity", "sum")
).round(2).reset_index()
monthly_summary.to_csv(OUT_DIR / "monthly_summary.csv", index=False)

top_products = clean_sales.groupby(["StockCode", "Description"]).agg(
    Revenue=("TotalPrice", "sum"),
    UnitsSold=("Quantity", "sum"),
    Orders=("Invoice", "nunique")
).round(2).sort_values("Revenue", ascending=False).head(50).reset_index()
top_products.to_csv(OUT_DIR / "top_50_products.csv", index=False)

print("Saved: monthly_summary.csv, top_50_products.csv")
print("\n✓ Cleaning complete.")
