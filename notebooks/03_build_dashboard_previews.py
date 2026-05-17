"""
Generates publication-quality dashboard visualisations.
These mirror what you'll build in Power BI — use them as both
README screenshots AND as a layout blueprint when you build the .pbix.
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch
from pathlib import Path

OUT = Path("screenshots")
OUT.mkdir(exist_ok=True)

# Consistent professional theme
NAVY = "#0a3d62"
TEAL = "#1e88a8"
ORANGE = "#e67e22"
RED = "#c0392b"
GREEN = "#27ae60"
GREY = "#7f8c8d"
LIGHT = "#ecf0f1"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#888",
    "axes.labelcolor": "#333",
    "xtick.color": "#555",
    "ytick.color": "#555",
})

# Load data
df = pd.read_csv("data/cleaned_retail.csv", parse_dates=["InvoiceDate"], low_memory=False)
sales = df[(~df["IsReturn"]) & (~df["IsNonProduct"]) & (df["Price"] > 0)].copy()
returns = df[(df["IsReturn"]) & (~df["IsNonProduct"])].copy()


# =====================================================================
# PAGE 1: EXECUTIVE OVERVIEW
# =====================================================================
fig = plt.figure(figsize=(16, 10), facecolor="white")
fig.suptitle("UK Retail Sales Dashboard — Executive Overview",
             fontsize=18, fontweight="bold", color=NAVY, y=0.97)
fig.text(0.5, 0.935, "Online Retail II  |  Dec 2009 – Dec 2011  |  Built by Nitesh Bhalerao",
         ha="center", fontsize=10, color=GREY, style="italic")

# KPI strip (4 cards)
kpi_revenue = sales["TotalPrice"].sum()
kpi_orders = sales["Invoice"].nunique()
kpi_customers = sales["CustomerID"].nunique()
kpi_aov = sales.groupby("Invoice")["TotalPrice"].sum().mean()

kpis = [
    ("TOTAL REVENUE", f"£{kpi_revenue/1e6:.2f}M", NAVY),
    ("ORDERS", f"{kpi_orders:,}", TEAL),
    ("UNIQUE CUSTOMERS", f"{kpi_customers:,}", ORANGE),
    ("AVG ORDER VALUE", f"£{kpi_aov:.0f}", GREEN),
]

for i, (label, value, color) in enumerate(kpis):
    ax = fig.add_axes([0.05 + i * 0.235, 0.78, 0.20, 0.10])
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_facecolor(LIGHT)
    ax.text(0.5, 0.7, label, ha="center", va="center", fontsize=10,
            color=GREY, fontweight="bold")
    ax.text(0.5, 0.3, value, ha="center", va="center", fontsize=22,
            color=color, fontweight="bold")

# Chart 1: Monthly revenue trend (top-left, wide)
ax1 = fig.add_axes([0.05, 0.42, 0.55, 0.30])
monthly = sales.groupby("YearMonth")["TotalPrice"].sum() / 1000
ax1.plot(range(len(monthly)), monthly.values, marker="o",
         color=NAVY, linewidth=2.5, markersize=6, markerfacecolor=ORANGE)
ax1.fill_between(range(len(monthly)), monthly.values, alpha=0.1, color=NAVY)
ax1.set_xticks(range(len(monthly)))
ax1.set_xticklabels(monthly.index, rotation=45, ha="right", fontsize=8)
ax1.set_title("Monthly Revenue Trend (£000s)", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax1.set_ylabel("Revenue (£000s)")
ax1.grid(axis="y", alpha=0.3, linestyle="--")
peak_idx = monthly.values.argmax()
ax1.annotate(f"Peak: Nov 2011\n£{monthly.iloc[peak_idx]:.0f}k",
             xy=(peak_idx, monthly.iloc[peak_idx]),
             xytext=(peak_idx-4, monthly.iloc[peak_idx]+50),
             fontsize=9, color=RED, fontweight="bold",
             arrowprops=dict(arrowstyle="->", color=RED, lw=1.5))

# Chart 2: Top 10 products (top-right)
ax2 = fig.add_axes([0.65, 0.42, 0.30, 0.30])
top10 = sales.groupby("Description")["TotalPrice"].sum().nlargest(10) / 1000
ax2.barh(range(len(top10)), top10.values[::-1], color=TEAL)
ax2.set_yticks(range(len(top10)))
ax2.set_yticklabels([d[:30] for d in top10.index[::-1]], fontsize=8)
ax2.set_title("Top 10 Products by Revenue (£000s)", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax2.grid(axis="x", alpha=0.3, linestyle="--")
ax2.set_xlabel("Revenue (£000s)")

# Chart 3: Revenue by country (bottom-left)
ax3 = fig.add_axes([0.05, 0.05, 0.40, 0.28])
country = sales.groupby("Country")["TotalPrice"].sum().nlargest(8) / 1000
colors_country = [NAVY if c == "United Kingdom" else TEAL for c in country.index]
ax3.bar(range(len(country)), country.values, color=colors_country)
ax3.set_xticks(range(len(country)))
ax3.set_xticklabels([c[:12] for c in country.index], rotation=35, ha="right", fontsize=8)
ax3.set_title("Top 8 Countries by Revenue (£000s)", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax3.grid(axis="y", alpha=0.3, linestyle="--")
ax3.set_yscale("log")
ax3.set_ylabel("Revenue (£000s, log)")

# Chart 4: Hour of day (bottom-middle)
ax4 = fig.add_axes([0.50, 0.05, 0.20, 0.28])
hour = sales.groupby("Hour")["TotalPrice"].sum() / 1000
hour = hour[(hour.index >= 6) & (hour.index <= 20)]
colors_hour = [ORANGE if h in [10, 12, 13] else TEAL for h in hour.index]
ax4.bar(hour.index, hour.values, color=colors_hour)
ax4.set_title("Revenue by Hour of Day", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax4.set_xlabel("Hour")
ax4.set_ylabel("Revenue (£000s)")
ax4.grid(axis="y", alpha=0.3, linestyle="--")

# Chart 5: Weekday (bottom-right)
ax5 = fig.add_axes([0.75, 0.05, 0.20, 0.28])
weekday_order = ["Monday","Tuesday","Wednesday","Thursday","Friday","Sunday"]
weekday = sales.groupby("Weekday")["TotalPrice"].sum().reindex(weekday_order) / 1000
colors_wd = [ORANGE if d == "Thursday" else TEAL for d in weekday.index]
ax5.bar(range(len(weekday)), weekday.values, color=colors_wd)
ax5.set_xticks(range(len(weekday)))
ax5.set_xticklabels([d[:3] for d in weekday.index], fontsize=9)
ax5.set_title("Revenue by Weekday", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax5.set_ylabel("Revenue (£000s)")
ax5.grid(axis="y", alpha=0.3, linestyle="--")

plt.savefig(OUT / "01_overview.png", dpi=130, bbox_inches="tight", facecolor="white")
plt.close()
print("✓ Page 1: Executive Overview")


# =====================================================================
# PAGE 2: RETURNS & WASTAGE
# =====================================================================
fig = plt.figure(figsize=(16, 10), facecolor="white")
fig.suptitle("Returns & Wastage Analysis", fontsize=18, fontweight="bold", color=NAVY, y=0.97)
fig.text(0.5, 0.935, "Where revenue is leaking — and which SKUs need a review",
         ha="center", fontsize=10, color=GREY, style="italic")

return_value = abs(returns["TotalPrice"].sum())
return_units = abs(returns["Quantity"].sum())
return_rate = len(returns) / len(df) * 100
return_revenue_pct = return_value / sales["TotalPrice"].sum() * 100

# KPI strip
kpis = [
    ("RETURN VALUE", f"£{return_value/1000:.0f}k", RED),
    ("UNITS RETURNED", f"{int(return_units):,}", ORANGE),
    ("RETURN RATE", f"{return_rate:.2f}%", NAVY),
    ("% OF REVENUE LOST", f"{return_revenue_pct:.2f}%", RED),
]
for i, (label, value, color) in enumerate(kpis):
    ax = fig.add_axes([0.05 + i * 0.235, 0.78, 0.20, 0.10])
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_facecolor(LIGHT)
    ax.text(0.5, 0.7, label, ha="center", va="center", fontsize=10, color=GREY, fontweight="bold")
    ax.text(0.5, 0.3, value, ha="center", va="center", fontsize=22, color=color, fontweight="bold")

# Returns over time
ax1 = fig.add_axes([0.05, 0.42, 0.55, 0.30])
ret_monthly = returns.copy()
ret_monthly["YearMonth"] = pd.to_datetime(ret_monthly["InvoiceDate"]).dt.to_period("M").astype(str)
ret_monthly_summary = ret_monthly.groupby("YearMonth")["TotalPrice"].sum().abs() / 1000
ax1.bar(range(len(ret_monthly_summary)), ret_monthly_summary.values, color=RED, alpha=0.7)
ax1.set_xticks(range(len(ret_monthly_summary)))
ax1.set_xticklabels(ret_monthly_summary.index, rotation=45, ha="right", fontsize=8)
ax1.set_title("Returns Value by Month (£000s)", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax1.set_ylabel("Returns Value (£000s)")
ax1.grid(axis="y", alpha=0.3, linestyle="--")

# Top returned products
ax2 = fig.add_axes([0.65, 0.42, 0.30, 0.30])
top_returns = returns.groupby("Description")["TotalPrice"].sum().abs().nlargest(8) / 1000
ax2.barh(range(len(top_returns)), top_returns.values[::-1], color=RED, alpha=0.7)
ax2.set_yticks(range(len(top_returns)))
ax2.set_yticklabels([d[:30] for d in top_returns.index[::-1]], fontsize=8)
ax2.set_title("Top Returned Products (£000s)", fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax2.grid(axis="x", alpha=0.3, linestyle="--")

# Return rate by product (with volume filter)
sales_by_sku = sales.groupby("StockCode")["Quantity"].sum()
returns_by_sku = returns.groupby("StockCode")["Quantity"].sum().abs()
return_rate_df = pd.DataFrame({"sold": sales_by_sku, "returned": returns_by_sku}).fillna(0)
return_rate_df = return_rate_df[return_rate_df["sold"] > 500]
return_rate_df["rate"] = (return_rate_df["returned"] / return_rate_df["sold"] * 100).clip(upper=100)
top_rate = return_rate_df.nlargest(10, "rate")

ax3 = fig.add_axes([0.05, 0.05, 0.55, 0.28])
ax3.barh(range(len(top_rate)), top_rate["rate"].values[::-1], color=ORANGE)
ax3.set_yticks(range(len(top_rate)))
ax3.set_yticklabels(top_rate.index[::-1], fontsize=8)
ax3.set_title("Products with Highest Return Rate (volume > 500 units)",
              fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax3.set_xlabel("Return Rate (%)")
ax3.grid(axis="x", alpha=0.3, linestyle="--")

# Insight box
ax4 = fig.add_axes([0.65, 0.05, 0.30, 0.28])
ax4.set_xticks([]); ax4.set_yticks([])
for spine in ax4.spines.values():
    spine.set_visible(False)
ax4.set_facecolor("#fff8e7")
ax4.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
              boxstyle="round,pad=0.02", facecolor="#fff8e7",
              edgecolor=ORANGE, linewidth=2, transform=ax4.transAxes))
insight_text = (
    "KEY FINDINGS\n\n"
    f"• £{return_value/1000:.0f}k lost to returns\n"
    f"  ({return_revenue_pct:.2f}% of gross sales)\n\n"
    "• Paper Craft Little Birdie is\n"
    "  a single-customer outlier\n"
    "  worth investigating\n\n"
    "• Returns spike alongside\n"
    "  sales spikes (Q4) — review\n"
    "  forecasting tolerances"
)
ax4.text(0.5, 0.5, insight_text, ha="center", va="center",
         fontsize=10, color=NAVY, fontweight="normal",
         transform=ax4.transAxes, linespacing=1.6)

plt.savefig(OUT / "02_returns.png", dpi=130, bbox_inches="tight", facecolor="white")
plt.close()
print("✓ Page 2: Returns & Wastage")


# =====================================================================
# PAGE 3: CUSTOMER INSIGHTS
# =====================================================================
fig = plt.figure(figsize=(16, 10), facecolor="white")
fig.suptitle("Customer Insights — Who buys, who churns, who's worth keeping",
             fontsize=18, fontweight="bold", color=NAVY, y=0.97)
fig.text(0.5, 0.935, "Pareto, retention and lifetime value patterns",
         ha="center", fontsize=10, color=GREY, style="italic")

cust_sales = sales[sales["CustomerID"].notna()]
cust_rev = cust_sales.groupby("CustomerID")["TotalPrice"].sum().sort_values(ascending=False)
cust_orders = cust_sales.groupby("CustomerID")["Invoice"].nunique()

one_time = (cust_orders == 1).sum()
repeat = (cust_orders > 1).sum()
total_cust = len(cust_orders)
median_ltv = cust_rev.median()

# KPI strip
kpis = [
    ("TOTAL CUSTOMERS", f"{total_cust:,}", NAVY),
    ("REPEAT BUYERS", f"{repeat:,}", GREEN),
    ("ONE-TIME BUYERS", f"{one_time:,}", ORANGE),
    ("MEDIAN LTV", f"£{median_ltv:.0f}", TEAL),
]
for i, (label, value, color) in enumerate(kpis):
    ax = fig.add_axes([0.05 + i * 0.235, 0.78, 0.20, 0.10])
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_facecolor(LIGHT)
    ax.text(0.5, 0.7, label, ha="center", va="center", fontsize=10, color=GREY, fontweight="bold")
    ax.text(0.5, 0.3, value, ha="center", va="center", fontsize=22, color=color, fontweight="bold")

# Pareto curve
ax1 = fig.add_axes([0.05, 0.42, 0.40, 0.30])
sorted_rev = cust_rev.sort_values(ascending=False).values
cumulative_pct = np.cumsum(sorted_rev) / sorted_rev.sum() * 100
cust_pct = np.arange(1, len(sorted_rev) + 1) / len(sorted_rev) * 100
ax1.plot(cust_pct, cumulative_pct, color=NAVY, linewidth=2.5)
ax1.fill_between(cust_pct, cumulative_pct, alpha=0.15, color=NAVY)
ax1.axvline(x=20, color=RED, linestyle="--", alpha=0.7)
ax1.axhline(y=77.2, color=RED, linestyle="--", alpha=0.7)
ax1.annotate("Top 20% =\n77.2% of revenue", xy=(20, 77.2),
             xytext=(35, 50), fontsize=10, color=RED, fontweight="bold",
             arrowprops=dict(arrowstyle="->", color=RED, lw=1.5))
ax1.set_xlabel("% of Customers (ranked)")
ax1.set_ylabel("Cumulative % of Revenue")
ax1.set_title("Customer Revenue Concentration (Pareto)",
              fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax1.grid(alpha=0.3, linestyle="--")

# Customer quintile chart
ax2 = fig.add_axes([0.55, 0.42, 0.40, 0.30])
quintile_data = pd.qcut(cust_rev.rank(method="first", ascending=False),
                        q=5, labels=["Q1 (top)", "Q2", "Q3", "Q4", "Q5 (bottom)"])
q_rev = cust_rev.groupby(quintile_data, observed=True).sum() / 1e6
q_rev = q_rev.reindex(["Q1 (top)", "Q2", "Q3", "Q4", "Q5 (bottom)"])
colors_q = [NAVY, TEAL, "#5dade2", "#aed6f1", "#d6eaf8"]
ax2.bar(range(len(q_rev)), q_rev.values, color=colors_q)
ax2.set_xticks(range(len(q_rev)))
ax2.set_xticklabels(q_rev.index, fontsize=9)
ax2.set_title("Revenue (£M) by Customer Quintile",
              fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax2.set_ylabel("Revenue (£M)")
ax2.grid(axis="y", alpha=0.3, linestyle="--")
for i, v in enumerate(q_rev.values):
    ax2.text(i, v + 0.2, f"£{v:.1f}M", ha="center", fontsize=9, fontweight="bold", color=NAVY)

# Repeat vs one-time donut
ax3 = fig.add_axes([0.05, 0.05, 0.30, 0.28])
sizes = [repeat, one_time]
labels = [f"Repeat ({repeat:,})", f"One-time ({one_time:,})"]
ax3.pie(sizes, labels=labels, colors=[GREEN, ORANGE], autopct="%1.1f%%",
        startangle=90, wedgeprops=dict(width=0.4),
        textprops={"fontsize": 10, "color": NAVY})
ax3.set_title("Repeat vs One-Time Buyers",
              fontsize=12, fontweight="bold", color=NAVY, loc="center")

# Orders per customer distribution
ax4 = fig.add_axes([0.42, 0.05, 0.25, 0.28])
order_bins = [1, 2, 5, 10, 20, 50, 500]
order_labels = ["1", "2-4", "5-9", "10-19", "20-49", "50+"]
order_dist = pd.cut(cust_orders, bins=order_bins, labels=order_labels,
                    include_lowest=True, right=False).value_counts().reindex(order_labels)
ax4.bar(range(len(order_dist)), order_dist.values, color=TEAL)
ax4.set_xticks(range(len(order_dist)))
ax4.set_xticklabels(order_dist.index, fontsize=9)
ax4.set_title("Orders per Customer",
              fontsize=12, fontweight="bold", color=NAVY, loc="left")
ax4.set_xlabel("Number of orders")
ax4.set_ylabel("Customers")
ax4.grid(axis="y", alpha=0.3, linestyle="--")

# Insight box
ax5 = fig.add_axes([0.72, 0.05, 0.23, 0.28])
ax5.set_xticks([]); ax5.set_yticks([])
for spine in ax5.spines.values():
    spine.set_visible(False)
ax5.set_facecolor("#e8f4f8")
ax5.add_patch(FancyBboxPatch((0.02, 0.02), 0.96, 0.96,
              boxstyle="round,pad=0.02", facecolor="#e8f4f8",
              edgecolor=TEAL, linewidth=2, transform=ax5.transAxes))
text = (
    "RECOMMENDATIONS\n\n"
    "1. Protect Q1 customers\n"
    "   with a VIP programme —\n"
    "   they are 77% of revenue\n\n"
    "2. Convert one-time buyers\n"
    "   — 28% of base, huge\n"
    "   re-engagement opportunity\n\n"
    "3. Win-back campaign for\n"
    "   90+ day inactive £1k+\n"
    "   customers"
)
ax5.text(0.5, 0.5, text, ha="center", va="center",
         fontsize=9.5, color=NAVY, transform=ax5.transAxes, linespacing=1.6)

plt.savefig(OUT / "03_customers.png", dpi=130, bbox_inches="tight", facecolor="white")
plt.close()
print("✓ Page 3: Customer Insights")

print("\nAll dashboard previews saved to /screenshots/")
