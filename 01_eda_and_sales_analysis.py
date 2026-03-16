"""
01_eda_and_sales_analysis.py
-----------------------------
Exploratory Data Analysis & Sales Performance Analysis

Key Questions:
  1. What is the overall revenue and order performance?
  2. Which months drive the most revenue?
  3. What are the top product categories?
  4. How do payment methods split?
  5. What is the order status breakdown?
  6. Which cities generate the most orders?
  7. What is the average order value by membership tier?

Author : Alapati Kavya Chowdary
Dataset: E-Commerce Grocery Store (5,000+ orders, 7 tables)
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ── Load all tables ───────────────────────────────────────────────────────────
orders      = pd.read_csv('data/orders.csv')
order_items = pd.read_csv('data/order_items.csv')
customers   = pd.read_csv('data/customers.csv')
products    = pd.read_csv('data/products.csv')
sellers     = pd.read_csv('data/sellers.csv')
coupons     = pd.read_csv('data/coupons.csv')
deliveries  = pd.read_csv('data/deliveries.csv')

# Merge for enriched analysis
orders_enriched = orders.merge(customers, on='customer_id', how='left')

print("=" * 65)
print("  E-COMMERCE GROCERY STORE — EDA & SALES ANALYSIS")
print("=" * 65)
print(f"\n📦 Dataset Overview:")
print(f"   Orders        : {len(orders):,}")
print(f"   Customers     : {len(customers):,}")
print(f"   Products      : {len(products):,}")
print(f"   Sellers       : {len(sellers):,}")
print(f"   Order Items   : {len(order_items):,}")
print(f"   Deliveries    : {len(deliveries):,}")

# ── 1. Revenue KPIs ───────────────────────────────────────────────────────────
total_rev    = orders[orders['order_status']=='delivered']['final_amount'].sum()
total_orders = len(orders)
delivered    = (orders['order_status']=='delivered').sum()
cancelled    = (orders['order_status']=='cancelled').sum()
avg_order    = orders['final_amount'].mean()
total_disc   = orders['discount_amount'].sum()
coupon_usage = orders['coupon_id'].notna().mean()

print(f"\n── REVENUE KPIs ─────────────────────────────────────────────")
print(f"  Total Revenue (delivered)  : ₹{total_rev:,.2f}")
print(f"  Total Orders               : {total_orders:,}")
print(f"  Delivered Orders           : {delivered:,} ({delivered/total_orders:.1%})")
print(f"  Cancelled Orders           : {cancelled:,} ({cancelled/total_orders:.1%})")
print(f"  Average Order Value        : ₹{avg_order:,.2f}")
print(f"  Total Discounts Given      : ₹{total_disc:,.2f}")
print(f"  Coupon Usage Rate          : {coupon_usage:.1%}")

# ── 2. Monthly Revenue ────────────────────────────────────────────────────────
month_order = ['Jan','Feb','Mar','Apr','May','Jun',
               'Jul','Aug','Sep','Oct','Nov','Dec']
monthly = (
    orders[orders['order_status']=='delivered']
    .groupby('order_month')['final_amount']
    .agg(['sum','count','mean'])
    .rename(columns={'sum':'revenue','count':'orders','mean':'avg_order'})
    .reindex(month_order).dropna()
)
print(f"\n── MONTHLY REVENUE ──────────────────────────────────────────")
for m, row in monthly.iterrows():
    bar = '█' * int(row['revenue'] / 15000)
    print(f"  {m:>3}  {bar:<25}  ₹{row['revenue']:>10,.0f}  ({int(row['orders'])} orders)")

# ── 3. Category Performance ───────────────────────────────────────────────────
items_products = order_items.merge(products[['product_id','category','price']], on='product_id')
items_orders   = items_products.merge(orders[['order_id','order_status']], on='order_id')
items_delivered = items_orders[items_orders['order_status']=='delivered']

cat_perf = (
    items_delivered.groupby('category')['subtotal']
    .agg(['sum','count'])
    .rename(columns={'sum':'revenue','count':'items_sold'})
    .sort_values('revenue', ascending=False)
)
print(f"\n── REVENUE BY PRODUCT CATEGORY ──────────────────────────────")
print(cat_perf.assign(revenue=cat_perf['revenue'].map('₹{:,.0f}'.format)).to_string())

# ── 4. Payment Method Analysis ────────────────────────────────────────────────
pay = (
    orders.groupby('payment_method')
    .agg(orders_count=('order_id','count'), revenue=('final_amount','sum'))
    .sort_values('orders_count', ascending=False)
)
pay['order_pct'] = pay['orders_count'] / len(orders) * 100
print(f"\n── PAYMENT METHOD BREAKDOWN ─────────────────────────────────")
print(pay.assign(
    revenue=pay['revenue'].map('₹{:,.0f}'.format),
    order_pct=pay['order_pct'].map('{:.1f}%'.format)
).to_string())

# ── 5. Order Status Breakdown ─────────────────────────────────────────────────
status = orders['order_status'].value_counts()
print(f"\n── ORDER STATUS BREAKDOWN ───────────────────────────────────")
for s, cnt in status.items():
    print(f"  {s:<15} : {cnt:,}  ({cnt/len(orders):.1%})")

# ── 6. City Performance ───────────────────────────────────────────────────────
city_perf = (
    orders[orders['order_status']=='delivered']
    .groupby('delivery_city')['final_amount']
    .agg(['sum','count'])
    .rename(columns={'sum':'revenue','count':'orders'})
    .sort_values('revenue', ascending=False)
)
print(f"\n── TOP CITIES BY REVENUE ────────────────────────────────────")
print(city_perf.assign(revenue=city_perf['revenue'].map('₹{:,.0f}'.format)).to_string())

# ── 7. Membership Tier Analysis ───────────────────────────────────────────────
tier_analysis = (
    orders_enriched[orders_enriched['order_status']=='delivered']
    .groupby('membership_tier')['final_amount']
    .agg(['mean','sum','count'])
    .rename(columns={'mean':'avg_order','sum':'total_revenue','count':'orders'})
    .sort_values('avg_order', ascending=False)
)
print(f"\n── MEMBERSHIP TIER ANALYSIS ─────────────────────────────────")
print(tier_analysis.assign(
    avg_order=tier_analysis['avg_order'].map('₹{:.0f}'.format),
    total_revenue=tier_analysis['total_revenue'].map('₹{:,.0f}'.format)
).to_string())

# ── Save summary ──────────────────────────────────────────────────────────────
summary = pd.Series({
    'total_orders':       total_orders,
    'total_revenue':      round(total_rev, 2),
    'avg_order_value':    round(avg_order, 2),
    'delivery_rate':      round(delivered/total_orders, 4),
    'cancellation_rate':  round(cancelled/total_orders, 4),
    'coupon_usage_rate':  round(coupon_usage, 4),
    'total_discounts':    round(total_disc, 2),
})
summary.to_csv('reports/summary_stats.csv', header=['value'])
print(f"\n✅ Summary saved → reports/summary_stats.csv")
print("▶  Run 02_coupon_campaign_analysis.py next.\n")
