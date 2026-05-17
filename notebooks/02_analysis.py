"""
Step 2: Analysis & Insight Generation
=======================================
Extracts the real findings that will appear in the dashboard and README.
Run after 01_clean_data.py.
"""

import pandas as pd
import numpy as np
from pathlib import Path

df = pd.read_csv("data/cleaned_retail.csv", parse_dates=["InvoiceDate"], low_memory=False)
sales = df[~df["IsReturn"] & ~df["IsNonProduct"] & (df["Price"] > 0)].copy()
returns = df[df["IsReturn"] & ~df["IsNonProduct"]].copy()

print("=" * 60)
print("KEY INSIGHTS — for README + Dashboard")
print("=" * 60)

# --- Insight 1: Pareto / customer concentration ---
print("\n[1] Customer Concentration (Pareto check)")
customer_rev = sales[sales["CustomerID"].notna()].groupby("CustomerID")["TotalPrice"].sum().sort_values(ascending=False)
total_rev_with_id = customer_rev.sum()
top20_pct_count = int(len(customer_rev) * 0.20)
top20_pct_rev = customer_rev.head(top20_pct_count).sum()
print(f"  Top 20% of customers ({top20_pct_count:,}) drive £{top20_pct_rev:,.0f} ({top20_pct_rev/total_rev_with_id*100:.1f}% of revenue)")

# --- Insight 2: Returns / wastage ---
print("\n[2] Returns Analysis")
total_returns_value = abs(returns["TotalPrice"].sum())
total_sales_value = sales["TotalPrice"].sum()
print(f"  Total revenue lost to returns: £{total_returns_value:,.0f}")
print(f"  Returns as % of gross sales: {total_returns_value/total_sales_value*100:.2f}%")

# Top return offenders
return_by_product = returns.groupby(["StockCode", "Description"]).agg(
    ReturnedUnits=("Quantity", lambda x: abs(x.sum())),
    ReturnedValue=("TotalPrice", lambda x: abs(x.sum()))
).sort_values("ReturnedValue", ascending=False).head(10)
print("\n  Top 5 most-returned products by value:")
print(return_by_product.head(5).to_string())

# --- Insight 3: Day-of-week & hour patterns ---
print("\n[3] When do customers buy?")
weekday_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
weekday_rev = sales.groupby("Weekday")["TotalPrice"].sum().reindex(weekday_order)
print("  Revenue by weekday:")
for day, rev in weekday_rev.items():
    if pd.notna(rev):
        print(f"    {day:10s}: £{rev:>12,.0f}")
peak_day = weekday_rev.idxmax()
print(f"  → Peak day: {peak_day}")

hour_rev = sales.groupby("Hour")["TotalPrice"].sum()
peak_hour = hour_rev.idxmax()
print(f"  → Peak hour: {peak_hour}:00 (£{hour_rev.max():,.0f})")
print(f"  → Top 3 hours: {hour_rev.nlargest(3).index.tolist()}")

# --- Insight 4: Geographic concentration ---
print("\n[4] Geographic split")
country_rev = sales.groupby("Country")["TotalPrice"].sum().sort_values(ascending=False)
print(f"  UK revenue: £{country_rev['United Kingdom']:,.0f} ({country_rev['United Kingdom']/country_rev.sum()*100:.1f}%)")
print(f"  Top 5 non-UK markets:")
for country, rev in country_rev[country_rev.index != "United Kingdom"].head(5).items():
    print(f"    {country:25s}: £{rev:>10,.0f}")

# --- Insight 5: Seasonality (Q4 boost) ---
print("\n[5] Seasonality")
monthly = sales.groupby("YearMonth")["TotalPrice"].sum()
print(f"  Highest revenue month: {monthly.idxmax()} (£{monthly.max():,.0f})")
print(f"  Lowest revenue month: {monthly.idxmin()} (£{monthly.min():,.0f})")
print(f"  Q4 vs Q1 multiplier: {monthly[monthly.index.str.endswith(('-10','-11','-12'))].mean() / monthly[monthly.index.str.endswith(('-01','-02','-03'))].mean():.2f}x")

# --- Insight 6: Cohort retention ---
print("\n[6] Customer Retention")
cust_first = sales[sales["CustomerID"].notna()].groupby("CustomerID")["InvoiceDate"].min().reset_index()
cust_first["FirstMonth"] = cust_first["InvoiceDate"].dt.to_period("M")
cust_orders = sales[sales["CustomerID"].notna()].groupby("CustomerID")["Invoice"].nunique()
one_time = (cust_orders == 1).sum()
print(f"  One-time customers: {one_time:,} ({one_time/len(cust_orders)*100:.1f}%)")
print(f"  Repeat customers: {len(cust_orders) - one_time:,} ({(len(cust_orders)-one_time)/len(cust_orders)*100:.1f}%)")

# --- Insight 7: Average Order Value ---
print("\n[7] Order Economics")
order_values = sales.groupby("Invoice")["TotalPrice"].sum()
print(f"  Median order value: £{order_values.median():.2f}")
print(f"  Mean order value:   £{order_values.mean():.2f}")
print(f"  Top 1% orders avg:  £{order_values.quantile(0.99):.2f}+")

print("\n" + "=" * 60)
print("Analysis complete. Numbers above will be used in README.")
print("=" * 60)
