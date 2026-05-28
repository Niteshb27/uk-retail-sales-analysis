# 🛒 UK Retail Sales & Wastage Analysis

> A 2-year deep dive into £20M of UK e-commerce transactions to find what
> drives revenue, where wastage is hiding, and which customers are worth
> protecting.

📊 **Dataset:** [UCI Online Retail II](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci) (~1.07M transactions, Dec 2009 – Dec 2011)
🛠️ **Tools:** Python (Pandas, NumPy), SQL (SQLite/DuckDB), Power BI, DAX, Matplotlib

![Power BI Dashboard](screenshots/powerbi_dashboard.png)

---

## Why I built this

I work in retail data day-to-day at Sainsbury's, where wastage and stock
accuracy are big topics. I wanted to take a different retailer's data and
ask: *if I were the analyst on this team, what would I tell them to do
differently?*

Specifically, three questions:

1. Which customers are actually driving revenue, and how exposed are we
   if a few of them leave?
2. Where is wastage hiding in the returns data?
3. When and where should we be running campaigns?

---

## Headline findings

### 1. Customer revenue is dangerously concentrated

The top 20% of customers (about 1,170 people) drive **77% of all
revenue** — more skewed than the classic 80/20. The single biggest
customer alone is worth £608k. If even five of these walked, it would
hit annual revenue by 6–8%.

**So what:** Build a VIP retention programme for the top quintile
*before* losing them. Treat it like account management, not marketing.

### 2. £735k is leaking out through returns

Returns total £735k across the period — **3.65% of gross sales**. Most
sit in normal product churn, but one SKU (PAPER CRAFT LITTLE BIRDIE) is
a clear outlier driven by a single bulk-cancellation. Worth a 30-minute
conversation with the buyer.

**So what:** Flag any product with return rate >10% on volumes >500 units
for review. Separately, investigate whether high-return SKUs share a
supplier or category.

### 3. Thursday lunch is the buying window

Revenue peaks on **Thursdays at 12:00**, and **80% of all revenue
happens between 10am and 3pm**. The site goes nearly silent before 8am
and after 7pm.

**So what:** Re-time email and ad campaigns to land Thursday morning.
Schedule customer support and live chat to the 10am–3pm window. There's
no point staffing late-night chat for a daytime audience.

### 4. UK is 86% of revenue — that's a risk

UK alone = £17.2M (85.7%). The next biggest market (EIRE) is just 3%.
There's enormous room to grow Netherlands, Germany and France
(combined £1.25M) — they already buy without any targeted marketing.

**So what:** A focused European expansion plan, starting with the markets
that *already* convert, would diversify the revenue base meaningfully.

### 5. November is the make-or-break month

November 2011 was the peak month at £1.46M — nearly **3x the worst
month** (Feb 2011, £509k). Q4 averages 1.74x Q1.

**So what:** Stock planning, marketing spend and staffing for Oct–Dec
needs separate forecasting logic from the rest of the year. Standard
demand models will under-shoot peak.

---

## What's in this repo

```
├── data/
│   ├── online_retail_II.csv      # raw Kaggle download (not committed)
│   ├── cleaned_retail.csv        # output of cleaning step
│   ├── monthly_summary.csv       # pre-aggregated for Power BI
│   └── top_50_products.csv
├── notebooks/
│   ├── 01_clean_data.py          # data cleaning + feature engineering
│   ├── 02_analysis.py            # insight generation
│   └── 03_build_dashboard_previews.py
├── sql/
│   ├── business_questions.sql    # 8 analyst questions in SQL
│   └── test_queries.py           # verifies queries against the data
├── dashboard/
│   ├── powerbi_build_guide.md    # step-by-step Power BI instructions
│   └── dax_measures.txt          # all DAX measures used
├── screenshots/
│   ├── 01_overview.png
│   ├── 02_returns.png
│   └── 03_customers.png
└── README.md
```

---

## How to run this yourself

```bash
# 1. Download the dataset from Kaggle (link above) and drop into /data
# 2. Run the pipeline
python3 notebooks/01_clean_data.py        # ~30 seconds
python3 notebooks/02_analysis.py          # ~10 seconds
python3 notebooks/03_build_dashboard_previews.py
python3 sql/test_queries.py               # verifies SQL on real data
```

---

## Data quality notes

A few things I had to make calls on while cleaning:

- **22.8% of rows had a missing CustomerID** — these are anonymous/guest
  checkouts. I kept them for revenue totals but excluded them from any
  customer-level analysis (LTV, retention, Pareto).
- **Cancellations are flagged with an Invoice starting with 'C'.** I
  separated these into a `IsReturn` boolean alongside negative-quantity
  rows. Wastage analysis runs against this filter.
- **5,634 rows are non-product adjustments** (POSTAGE, BANK CHARGES,
  manual ADJUST entries). Excluded from product-level analysis but kept
  in revenue totals where relevant.
- **352 rows had quantities > 1,000.** I checked these manually — most
  are legitimate bulk B2B orders, retained.
- **One transaction had Quantity = 80,995** (PAPER CRAFT LITTLE BIRDIE).
  This single transaction is the reason that product appears at the top
  of every "most returned" list — flagged in the analysis rather than
  excluded.

---

## SQL business questions answered

The `sql/business_questions.sql` file walks through 8 questions an
analyst would face on day one of a retail role:

1. Top 10 products by revenue *(basic aggregation)*
2. Month-over-month revenue growth *(LAG window function)*
3. Customer concentration via quintile *(NTILE + window aggregation)*
4. Products with the highest return rate *(joined CTEs)*
5. Hour-of-day buying patterns
6. Top 10 customers by lifetime value *(RANK window function)*
7. Country revenue with running totals *(SUM OVER)*
8. At-risk high-value customers *(DATEDIFF filtering)*

Each one is annotated with the business question, the SQL technique used,
and the finding.

---

## What I'd do next if I had another week

- Build a churn prediction model in Scikit-learn rather than just flagging
  90-day-inactive customers
- Pull in UK weather data and test whether it predicts seasonal SKU mix
- Build an RFM segmentation directly in Power BI using DAX
- Set up incremental refresh so the dashboard could handle 5+ years of data

---

**Built by Nitesh Bhalerao** — Data Analyst, London
📧 niteshbhalerao2704@gmail.com
🔗 [LinkedIn](https://linkedin.com/in/niteshbhalerao2704) · [GitHub](https://github.com/Niteshb27)
