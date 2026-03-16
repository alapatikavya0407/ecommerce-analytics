"""
03_customer_engagement_analysis.py
------------------------------------
Customer Engagement & Behaviour Analysis

Analyses:
  - Customer purchase frequency and loyalty
  - RFM (Recency, Frequency, Monetary) segmentation
  - Repeat vs one-time buyers
  - High-value customer profiles
  - Churn risk identification

Author : Alapati Kavya Chowdary
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

RED   = '#DC2626'; GREEN = '#16A34A'; BLUE  = '#2563EB'
ORANGE= '#EA580C'; GRAY  = '#6B7280'; BG    = '#F9FAFB'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'axes.spines.top': False,
    'axes.spines.right': False, 'axes.facecolor': BG,
    'figure.facecolor': 'white', 'axes.titlesize': 12,
    'axes.titleweight': 'bold',
})

orders    = pd.read_csv('data/orders.csv')
customers = pd.read_csv('data/customers.csv')
orders['order_date'] = pd.to_datetime(orders['order_date'])

print("=" * 65)
print("  CUSTOMER ENGAGEMENT & BEHAVIOUR ANALYSIS")
print("=" * 65)

# ── RFM Analysis ──────────────────────────────────────────────────────────────
snapshot_date = orders['order_date'].max() + pd.Timedelta(days=1)

delivered_orders = orders[orders['order_status'] == 'delivered']

rfm = (
    delivered_orders.groupby('customer_id')
    .agg(
        last_order_date = ('order_date', 'max'),
        frequency       = ('order_id', 'count'),
        monetary        = ('final_amount', 'sum'),
    )
    .reset_index()
)
rfm['recency'] = (snapshot_date - rfm['last_order_date']).dt.days

# Score each dimension 1–5
rfm['r_score'] = pd.qcut(rfm['recency'],   5, labels=[5,4,3,2,1]).astype(int)
rfm['f_score'] = pd.qcut(rfm['frequency'].rank(method='first'), 5, labels=[1,2,3,4,5]).astype(int)
rfm['m_score'] = pd.qcut(rfm['monetary'],  5, labels=[1,2,3,4,5]).astype(int)
rfm['rfm_score'] = rfm['r_score'] + rfm['f_score'] + rfm['m_score']

# Segment
def rfm_segment(score):
    if score >= 13: return 'Champions'
    elif score >= 10: return 'Loyal Customers'
    elif score >= 7:  return 'Potential Loyalists'
    elif score >= 5:  return 'At Risk'
    else:             return 'Lost Customers'

rfm['segment'] = rfm['rfm_score'].apply(rfm_segment)

seg_stats = (
    rfm.groupby('segment')
    .agg(customers=('customer_id','count'),
         avg_recency=('recency','mean'),
         avg_frequency=('frequency','mean'),
         avg_monetary=('monetary','mean'),
         total_revenue=('monetary','sum'))
    .sort_values('avg_monetary', ascending=False)
)

print(f"\n── RFM CUSTOMER SEGMENTATION ────────────────────────────────")
print(seg_stats.assign(
    avg_recency=seg_stats['avg_recency'].map('{:.0f} days'.format),
    avg_frequency=seg_stats['avg_frequency'].map('{:.1f} orders'.format),
    avg_monetary=seg_stats['avg_monetary'].map('₹{:.0f}'.format),
    total_revenue=seg_stats['total_revenue'].map('₹{:,.0f}'.format),
).to_string())

# ── Repeat vs One-Time Buyers ────────────────────────────────────────────────
order_counts = delivered_orders.groupby('customer_id')['order_id'].count()
repeat_buyers  = (order_counts > 1).sum()
one_time       = (order_counts == 1).sum()
total_customers= len(order_counts)

print(f"\n── REPEAT vs ONE-TIME BUYERS ────────────────────────────────")
print(f"  Total active customers  : {total_customers:,}")
print(f"  Repeat buyers           : {repeat_buyers:,} ({repeat_buyers/total_customers:.1%})")
print(f"  One-time buyers         : {one_time:,} ({one_time/total_customers:.1%})")
print(f"  Avg orders (repeat)     : {order_counts[order_counts>1].mean():.1f}")
print(f"  Revenue from repeat     : ₹{delivered_orders[delivered_orders['customer_id'].isin(order_counts[order_counts>1].index)]['final_amount'].sum():,.2f}")

# ── High-Value Customers ──────────────────────────────────────────────────────
top_customers = (
    rfm.nlargest(20, 'monetary')
    .merge(customers[['customer_id','city','membership_tier']], on='customer_id')
)
print(f"\n── TOP 10 HIGH-VALUE CUSTOMERS ──────────────────────────────")
print(top_customers[['customer_id','city','membership_tier',
                      'frequency','monetary','segment']].head(10).assign(
    monetary=top_customers['monetary'].map('₹{:,.0f}'.format)
).to_string(index=False))

# ── Membership Tier Engagement ────────────────────────────────────────────────
tier_eng = (
    delivered_orders.merge(customers[['customer_id','membership_tier']], on='customer_id')
    .groupby('membership_tier')
    .agg(orders=('order_id','count'),
         revenue=('final_amount','sum'),
         avg_order=('final_amount','mean'),
         unique_customers=('customer_id','nunique'))
    .sort_values('avg_order', ascending=False)
)
print(f"\n── MEMBERSHIP TIER ENGAGEMENT ───────────────────────────────")
print(tier_eng.assign(
    revenue=tier_eng['revenue'].map('₹{:,.0f}'.format),
    avg_order=tier_eng['avg_order'].map('₹{:.0f}'.format)
).to_string())

# ── Visualisations ────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Plot 1 — RFM Segments
ax = axes[0,0]
seg_order = ['Champions','Loyal Customers','Potential Loyalists','At Risk','Lost Customers']
seg_counts = rfm['segment'].value_counts().reindex(seg_order)
colors_s = [GREEN,'#22C55E',BLUE,ORANGE,RED]
bars = ax.bar(seg_counts.index, seg_counts.values, color=colors_s, edgecolor='white')
for bar, val in zip(bars, seg_counts.values):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
            str(val), ha='center', va='bottom', fontsize=9, fontweight='bold')
ax.set_title('Customer RFM Segments'); ax.set_ylabel('Number of Customers')
ax.tick_params(axis='x', labelsize=8, rotation=15)

# Plot 2 — Revenue by Segment
ax = axes[0,1]
seg_rev = rfm.groupby('segment')['monetary'].sum().reindex(seg_order)/1000
bars = ax.bar(seg_rev.index, seg_rev.values, color=colors_s, edgecolor='white')
for bar, val in zip(bars, seg_rev.values):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
            f'₹{val:.0f}K', ha='center', va='bottom', fontsize=8, fontweight='bold')
ax.set_title('Revenue by RFM Segment'); ax.set_ylabel('Revenue (₹ Thousands)')
ax.tick_params(axis='x', labelsize=8, rotation=15)

# Plot 3 — Order Frequency Distribution
ax = axes[1,0]
freq_dist = order_counts.value_counts().sort_index()
freq_dist = freq_dist[freq_dist.index <= 20]
ax.bar(freq_dist.index, freq_dist.values, color=BLUE, edgecolor='white')
ax.set_title('Customer Order Frequency Distribution')
ax.set_xlabel('Number of Orders'); ax.set_ylabel('Number of Customers')
ax.axvline(order_counts.mean(), color=RED, linestyle='--',
           label=f'Avg: {order_counts.mean():.1f}'); ax.legend(fontsize=9)

# Plot 4 — Membership Tier Revenue
ax = axes[1,1]
tier_order = ['Platinum','Gold','Silver','Bronze']
tier_rev   = tier_eng['revenue_raw'] if 'revenue_raw' in tier_eng.columns else \
             delivered_orders.merge(customers[['customer_id','membership_tier']], on='customer_id') \
             .groupby('membership_tier')['final_amount'].sum().reindex(tier_order)
colors_t = ['#7C3AED',GREEN,BLUE,ORANGE]
bars = ax.bar(tier_rev.index, tier_rev.values/1000, color=colors_t, edgecolor='white')
for bar, val in zip(bars, tier_rev.values/1000):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
            f'₹{val:.0f}K', ha='center', va='bottom', fontsize=9, fontweight='bold')
ax.set_title('Revenue by Membership Tier')
ax.set_ylabel('Revenue (₹ Thousands)')

plt.suptitle('Customer Engagement & RFM Analysis', fontsize=14, fontweight='bold', y=1.01)
plt.tight_layout()
plt.savefig('visuals/02_customer_engagement.png', dpi=150, bbox_inches='tight')
plt.close()

rfm.to_csv('reports/customer_rfm_scores.csv', index=False)
print(f"\n✅ Engagement chart  → visuals/02_customer_engagement.png")
print(f"✅ RFM scores        → reports/customer_rfm_scores.csv")
print("▶  Run 04_sql_analysis.py next.\n")
