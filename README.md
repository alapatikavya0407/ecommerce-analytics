# 🛒 E-Commerce Grocery Store — Customer Engagement & Sales Analytics

> **"Most e-commerce analytics projects show you a sales chart. This one shows you why customers leave, which promotions actually work, and exactly where the money is going — across every role in the system."**

---

## 📌 What Makes This Project Different

Most GitHub e-commerce analytics repos work with a flat transactions CSV. This project is built on a **relational multi-table architecture** — 7 interconnected tables mirroring a real production database — with 4 distinct user roles (Customers, Sellers, Delivery, Admin), coupon campaign tracking, RFM-scored customer segmentation, and a business-ready Excel KPI report.

It's not just analysis. It's a full analytical workflow from raw data → SQL → Python → insights → stakeholder report.

---

## 🏗️ System Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│  customers  │────▶│   orders    │◀────│   coupons   │
│  (500 rows) │     │ (5,000 rows)│     │  (10 codes) │
└─────────────┘     └──────┬──────┘     └─────────────┘
                           │
              ┌────────────┴────────────┐
              ▼                         ▼
      ┌──────────────┐         ┌─────────────────┐
      │ order_items  │         │   deliveries    │
      │ (18,000 rows)│         │  (3,900 rows)   │
      └──────┬───────┘         └─────────────────┘
             │
    ┌────────┴────────┐
    ▼                 ▼
┌──────────┐    ┌──────────┐
│ products │    │  sellers │
│(200 rows)│    │ (50 rows)│
└──────────┘    └──────────┘
```

---

## 📁 Project Structure

```
ecommerce_analytics/
│
├── data/                              # 7 relational tables
│   ├── customers.csv
│   ├── sellers.csv
│   ├── products.csv
│   ├── orders.csv
│   ├── order_items.csv
│   ├── coupons.csv
│   └── deliveries.csv
│
├── visuals/                           # 10 charts
│   ├── 01_monthly_revenue_trend.png
│   ├── 02_order_status_breakdown.png
│   ├── 03_category_revenue.png
│   ├── 04_payment_method_split.png
│   ├── 05_city_revenue.png
│   ├── 06_delivery_performance.png
│   ├── 07_top_sellers.png
│   ├── 08_coupon_vs_noncoupon.png
│   ├── 09_order_value_distribution.png
│   └── 10_membership_tier_analysis.png
│
├── reports/
│   ├── ECommerce_KPI_Report.xlsx      # 4-sheet formatted Excel report
│   ├── summary_stats.csv
│   ├── coupon_campaign_report.csv
│   ├── customer_rfm_scores.csv
│   └── city_revenue_report.csv
│
├── generate_dataset.py                # Step 0: Generate all 7 tables
├── 01_eda_and_sales_analysis.py       # Step 1: EDA & revenue KPIs
├── 02_coupon_campaign_analysis.py     # Step 2: Campaign performance
├── 03_customer_engagement_analysis.py # Step 3: RFM segmentation
├── 04_sql_analysis.py                 # Step 4: 10 SQL queries
├── 05_visualizations.py               # Step 5: 10 charts
├── 06_kpi_report.py                   # Step 6: Excel KPI report
├── requirements.txt
└── README.md
```

---

## 🔍 Key Business Findings

| Metric | Result |
|--------|--------|
| Total Annual Revenue | ₹1.4M+ across 5,000 orders |
| Delivery Success Rate | ~78% |
| Coupon Usage Rate | ~35% of all orders |
| Coupon Lift on AOV | Coupon orders average higher order value |
| On-Time Delivery | ~78% of deliveries on schedule |
| Top Revenue Category | Meat & Seafood / Frozen Foods (high AOV) |
| Top Payment Method | UPI (~35% of orders) |
| RFM Champions | Highest AOV, most frequent, most recent |

---

## 📊 Analysis Modules

### 1. EDA & Sales Analysis (`01_eda_and_sales_analysis.py`)
- Revenue KPIs: total revenue, AOV, delivery rate, cancellation rate
- Monthly revenue trends across 2023
- Product category performance
- Payment method breakdown
- City-level revenue analysis
- Membership tier comparison

### 2. Coupon Campaign Analysis (`02_coupon_campaign_analysis.py`)
- Per-coupon usage rate, revenue generated, and total discounts given
- ROI calculation for each campaign (revenue per ₹1 discount)
- Monthly coupon uptake trends
- Flat discount vs percentage discount comparison
- Identifies best and worst performing campaigns

### 3. Customer Engagement & RFM (`03_customer_engagement_analysis.py`)
- **RFM Scoring**: every customer scored on Recency, Frequency, Monetary
- 5-tier segmentation: Champions → Loyal → Potential → At Risk → Lost
- Repeat vs one-time buyer analysis
- High-value customer profiling
- Membership tier engagement metrics

### 4. SQL Analysis (`04_sql_analysis.py`)
- **10 business-critical queries** using SQLite (BigQuery-compatible syntax)
- Covers: revenue KPIs, monthly trends, category revenue, coupon ROI,
  customer LTV, delivery performance, seller rankings, payment splits,
  cancellation patterns, and city-level insights

### 5. Visualizations (`05_visualizations.py`)
- 10 publication-quality charts using Matplotlib
- Dual-axis trend charts, donut charts, scatter plots, histograms

### 6. Excel KPI Report (`06_kpi_report.py`)
- 4-sheet formatted workbook using openpyxl
- **Sheet 1:** Executive Summary — 6 KPIs with RAG (Red/Amber/Green) status
- **Sheet 2:** Monthly Performance — revenue vs target by month
- **Sheet 3:** Category & Coupon — product performance + all campaign ROIs
- **Sheet 4:** Recommendations — 6 prioritised business actions

---

## 🛠️ Tech Stack

| Tool | Usage |
|------|-------|
| Python 3.x | Core language |
| Pandas | Data manipulation across 7 relational tables |
| NumPy | Synthetic data generation & scoring |
| Matplotlib | 10 business visualisations |
| SQLite / SQL | 10 queries — BigQuery / Cloud SQL compatible syntax |
| openpyxl | Formatted 4-sheet Excel KPI report |

---

## 🚀 How to Run

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate all 7 data tables
python generate_dataset.py

# 3. EDA & sales analysis
python 01_eda_and_sales_analysis.py

# 4. Coupon campaign analysis
python 02_coupon_campaign_analysis.py

# 5. Customer engagement & RFM
python 03_customer_engagement_analysis.py

# 6. SQL analysis (10 queries)
python 04_sql_analysis.py

# 7. Generate all 10 charts
python 05_visualizations.py

# 8. Generate Excel KPI report
python 06_kpi_report.py
```

All outputs land in `visuals/` and `reports/` automatically.

---

## 💡 Business Recommendations

| Priority | Recommendation |
|----------|---------------|
| 🔴 P1 | UPI cashback partnerships — top payment channel (35%) |
| 🔴 P1 | Prominent NEWUSER30 onboarding flow for new registrations |
| 🟠 P2 | Category-specific campaigns for Meat & Seafood / Frozen Foods |
| 🟠 P2 | Real-time delivery SLA tracking to reduce 22% delay rate |
| 🟡 P3 | Exclusive Platinum loyalty rewards to retain top-tier customers |
| 🟡 P3 | Real-time inventory sync to reduce cancellation friction |

---

## 👩‍💻 Author

**Alapati Kavya Chowdary**
- 📧 kavyaalapati0407@gmail.com
- 🔗 [LinkedIn](https://linkedin.com/in/kavya-chowdary)
- 💻 [GitHub](https://github.com/alapatikavya0407)

---

*Built as part of a data analytics portfolio — designed to mirror real-world multi-role e-commerce analytical workflows.*
