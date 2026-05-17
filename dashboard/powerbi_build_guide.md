# Power BI Build Guide — UK Retail Sales Dashboard

This guide walks you through building a 3-page Power BI dashboard from the
cleaned dataset. Total time: **2-3 hours** if you're new to Power BI,
**1 hour** if you've used it before.

You'll need:
- **Power BI Desktop** (free download from powerbi.com — Windows only)
- The `cleaned_retail.csv` file from this repo
- A free Microsoft account (any @outlook.com / @hotmail.com works)

---

## Step 1: Load the data (5 min)

1. Open Power BI Desktop
2. Click **Get Data → Text/CSV**
3. Browse to `data/cleaned_retail.csv` → Open
4. Click **Transform Data** (don't click Load yet)
5. In Power Query Editor:
   - Make sure `InvoiceDate` is set to **Date/Time**
   - `TotalPrice` and `Price` are **Decimal Number**
   - `Quantity` is **Whole Number**
   - `IsReturn` and `IsNonProduct` are **True/False**
6. Click **Close & Apply**

---

## Step 2: Create a Date Table (5 min)

Power BI needs a separate date table for time intelligence to work.

1. **Modeling tab → New Table**
2. Paste this DAX:

```dax
DateTable =
ADDCOLUMNS(
    CALENDAR(DATE(2009,12,1), DATE(2011,12,31)),
    "Year", YEAR([Date]),
    "Month", MONTH([Date]),
    "MonthName", FORMAT([Date], "MMM"),
    "YearMonth", FORMAT([Date], "YYYY-MM"),
    "Quarter", "Q" & FORMAT([Date], "Q"),
    "WeekdayName", FORMAT([Date], "dddd"),
    "WeekdayNum", WEEKDAY([Date], 2)
)
```

3. **Modeling → Mark as Date Table** → select `Date` column
4. **Model view** → drag `DateTable[Date]` to `retail[InvoiceDate]` (creates relationship)

---

## Step 3: Create DAX Measures (15 min)

**Right-click on `retail` table → New Measure** for each. Paste all of these one at a time:

```dax
Total Revenue =
CALCULATE(
    SUM(retail[TotalPrice]),
    retail[IsReturn] = FALSE,
    retail[IsNonProduct] = FALSE,
    retail[Price] > 0
)
```

```dax
Total Orders =
CALCULATE(
    DISTINCTCOUNT(retail[Invoice]),
    retail[IsReturn] = FALSE,
    retail[IsNonProduct] = FALSE
)
```

```dax
Total Customers =
CALCULATE(
    DISTINCTCOUNT(retail[CustomerID]),
    retail[IsReturn] = FALSE,
    retail[CustomerID] <> BLANK()
)
```

```dax
Avg Order Value =
DIVIDE([Total Revenue], [Total Orders])
```

```dax
Total Returns Value =
CALCULATE(
    SUMX(retail, ABS(retail[TotalPrice])),
    retail[IsReturn] = TRUE,
    retail[IsNonProduct] = FALSE
)
```

```dax
Return Rate % =
DIVIDE(
    CALCULATE(COUNTROWS(retail), retail[IsReturn] = TRUE),
    COUNTROWS(retail)
) * 100
```

```dax
Revenue YoY % =
VAR Current_Rev = [Total Revenue]
VAR Prev_Rev =
    CALCULATE([Total Revenue], SAMEPERIODLASTYEAR(DateTable[Date]))
RETURN
    DIVIDE(Current_Rev - Prev_Rev, Prev_Rev) * 100
```

```dax
Running Total Revenue =
CALCULATE(
    [Total Revenue],
    FILTER(
        ALLSELECTED(DateTable[Date]),
        DateTable[Date] <= MAX(DateTable[Date])
    )
)
```

```dax
% of Total Revenue =
DIVIDE([Total Revenue], CALCULATE([Total Revenue], ALL(retail)))
```

**Format tip:** select each measure → Format pane → set Currency (£) or
Percentage where appropriate.

---

## Step 4: Build Page 1 — Executive Overview (30 min)

**Match the screenshot in `/screenshots/01_overview.png`**

### Layout (top to bottom):

**Title text box** at top: "UK Retail Sales Dashboard — Executive Overview"

**KPI Cards (4 across the top):**
- Card visual × 4
- Drag in: `Total Revenue`, `Total Orders`, `Total Customers`, `Avg Order Value`
- Format: navy/teal/orange/green for color variety

**Monthly Revenue Trend (line chart, large, top-left):**
- Visual: Line Chart
- X-axis: `DateTable[YearMonth]`
- Y-axis: `Total Revenue`
- Title: "Monthly Revenue Trend"

**Top 10 Products (bar chart, top-right):**
- Visual: Clustered Bar Chart (horizontal)
- Y-axis: `retail[Description]`
- X-axis: `Total Revenue`
- Filter visual: Top N = 10 by Total Revenue

**Country Revenue (bar chart, bottom-left):**
- Visual: Clustered Column Chart
- X-axis: `retail[Country]`
- Y-axis: `Total Revenue`
- Filter: Top N = 8

**Hour of Day (column chart, bottom-middle):**
- Visual: Clustered Column Chart
- X-axis: `retail[Hour]`
- Y-axis: `Total Revenue`

**Weekday (column chart, bottom-right):**
- Visual: Clustered Column Chart
- X-axis: `retail[Weekday]` (set sort by `WeekdayNum`)
- Y-axis: `Total Revenue`

**Slicers (left side panel):**
- Date range slicer using `DateTable[Date]`
- Country slicer using `retail[Country]`

---

## Step 5: Build Page 2 — Returns & Wastage (20 min)

**Match `/screenshots/02_returns.png`**

**KPI cards:** `Total Returns Value`, units returned (use `Returns Units = CALCULATE(SUMX(retail, ABS(retail[Quantity])), retail[IsReturn]=TRUE)`), `Return Rate %`

**Returns by Month** — Column chart, X = YearMonth, Y = Total Returns Value, color red

**Top Returned Products** — Bar chart, Y = Description, X = Total Returns Value, Top N = 10

**Return Rate by Product** — Bar chart with a measure-based filter (volume > 500 units)

**Text box** with key findings — copy from README.md

---

## Step 6: Build Page 3 — Customer Insights (30 min)

**Match `/screenshots/03_customers.png`**

**KPI cards:** Total Customers, Repeat Customers, One-time Customers, Median LTV

**Pareto chart** — Line chart with combined column. Create a measure:
```dax
Customer Rank =
RANKX(ALL(retail[CustomerID]), [Total Revenue],, DESC, Dense)
```

**Customer quintile** — Use the SQL Q3 logic in Power Query: group customers into 5 buckets using `Table.AddRankColumn`.

**Donut chart** — Repeat vs one-time (calculated columns)

**Orders distribution** — Histogram-style column chart

---

## Step 7: Polish & publish (15 min)

### Polish
- **Theme:** View tab → Themes → "Executive" or build a custom theme matching navy/teal
- **Page background:** light grey (#F4F6F8)
- **Add slicers** to every page for Country and Date
- **Sync slicers** across pages: View → Sync Slicers
- **Tooltips:** Customize on the most important visuals

### Publish
1. **Sign in:** top-right corner of Power BI Desktop with your Microsoft account
2. **Home → Publish → My Workspace**
3. Once published, go to **app.powerbi.com**
4. Find your report → **File → Embed Report → Publish to Web (public)**
5. Copy the link → **paste into your CV and README**

⚠️ **Note:** "Publish to web" makes it publicly viewable. Don't do this for
real client data — but this is a public Kaggle dataset, so it's fine.

---

## What you can talk about in interviews

When the interviewer asks about this project, here's the structure:

> *"It's a 2-year analysis of a UK retailer's transaction data. The
> headline finding was that 20% of customers drove 77% of revenue —
> which I think is a real risk if you're not actively managing those
> accounts. I built it in Power BI with a star schema and a separate
> date table for time intelligence, and I wrote DAX measures for things
> like running totals and YoY growth. The dashboard has three pages:
> executive overview, returns analysis, and customer insights. The
> returns page was the most interesting because I found one SKU was
> almost entirely driven by a single customer's bulk-cancel — that's
> the kind of thing you only catch if you actually dig into the data."*

That answer hits: business framing, technical depth, DAX, data modelling,
and analytical instinct. All in 30 seconds.

---

**Built by Nitesh Bhalerao**
