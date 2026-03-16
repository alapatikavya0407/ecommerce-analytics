"""
05_visualizations.py
---------------------
Generates all dashboard charts for the E-Commerce Analytics project.

Charts:
  01. Monthly revenue trend
  02. Order status breakdown
  03. Category revenue bar chart
  04. Payment method split (donut)
  05. City revenue heatmap
  06. Delivery performance
  07. Top 10 sellers by revenue
  08. Coupon usage vs revenue
  09. Order value distribution
  10. Customer membership tier revenue

Author : Alapati Kavya Chowdary
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import warnings
warnings.filterwarnings('ignore')

RED   = '#DC2626'; GREEN  = '#16A34A'; BLUE   = '#2563EB'
LBLUE = '#BFDBFE'; ORANGE = '#EA580C'; GRAY   = '#6B7280'
PURPLE= '#7C3AED'; BG     = '#F9FAFB'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'axes.spines.top': False,
    'axes.spines.right': False, 'axes.facecolor': BG,
    'figure.facecolor': 'white', 'axes.titlesize': 12,
    'axes.titleweight': 'bold', 'axes.labelsize': 10,
    'xtick.labelsize': 9, 'ytick.labelsize': 9,
})

orders      = pd.read_csv('data/orders.csv')
order_items = pd.read_csv('data/order_items.csv')
customers   = pd.read_csv('data/customers.csv')
products    = pd.read_csv('data/products.csv')
sellers     = pd.read_csv('data/sellers.csv')
coupons     = pd.read_csv('data/coupons.csv')
deliveries  = pd.read_csv('data/deliveries.csv')

month_order = ['Jan','Feb','Mar','Apr','May','Jun',
               'Jul','Aug','Sep','Oct','Nov','Dec']
delivered   = orders[orders['order_status']=='delivered']

print("Generating visualizations...")

# ── Chart 1: Monthly Revenue Trend ───────────────────────────────────────────
monthly_rev = (delivered.groupby('order_month')['final_amount']
               .sum().reindex(month_order).fillna(0))
monthly_ord = (orders.groupby('order_month')['order_id']
               .count().reindex(month_order).fillna(0))

fig, ax1 = plt.subplots(figsize=(12,5))
ax2 = ax1.twinx()
ax1.bar(monthly_rev.index, monthly_rev.values/1000, color=LBLUE, alpha=0.8, label='Revenue')
ax2.plot(monthly_ord.index, monthly_ord.values, color=RED, marker='o',
         linewidth=2, markersize=6, label='Orders')
ax1.set_title('Monthly Revenue & Order Volume Trend (2023)')
ax1.set_xlabel('Month'); ax1.set_ylabel('Revenue (₹ Thousands)', color=BLUE)
ax2.set_ylabel('Number of Orders', color=RED)
ax1.tick_params(axis='y', labelcolor=BLUE)
ax2.tick_params(axis='y', labelcolor=RED)
lines = ax1.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
labels= ax1.get_legend_handles_labels()[1] + ax2.get_legend_handles_labels()[1]
ax1.legend(lines, labels, fontsize=9)
plt.tight_layout()
plt.savefig('visuals/01_monthly_revenue_trend.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 1: Monthly revenue trend")

# ── Chart 2: Order Status Breakdown (donut) ───────────────────────────────────
status_counts = orders['order_status'].value_counts()
fig, ax = plt.subplots(figsize=(7,5))
colors_st = [GREEN, RED, ORANGE, BLUE]
ax.pie(status_counts.values, colors=colors_st, startangle=90,
       wedgeprops=dict(width=0.5, edgecolor='white', linewidth=2))
ax.text(0, 0, f"{len(orders):,}\nOrders", ha='center', va='center',
        fontsize=13, fontweight='bold')
ax.set_title('Order Status Breakdown')
ax.legend(handles=[mpatches.Patch(facecolor=c, label=f"{s} ({v:,})")
                   for c,s,v in zip(colors_st, status_counts.index, status_counts.values)],
          loc='lower center', bbox_to_anchor=(0.5,-0.08), ncol=2, fontsize=9)
plt.tight_layout()
plt.savefig('visuals/02_order_status_breakdown.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 2: Order status breakdown")

# ── Chart 3: Category Revenue ─────────────────────────────────────────────────
items_products = order_items.merge(products[['product_id','category']], on='product_id')
items_orders   = items_products.merge(orders[['order_id','order_status']], on='order_id')
cat_rev = (items_orders[items_orders['order_status']=='delivered']
           .groupby('category')['subtotal'].sum().sort_values())

fig, ax = plt.subplots(figsize=(9,6))
colors_c = [GREEN if v > cat_rev.mean() else BLUE for v in cat_rev.values]
bars = ax.barh(cat_rev.index, cat_rev.values/1000, color=colors_c, edgecolor='white')
for bar, val in zip(bars, cat_rev.values/1000):
    ax.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2,
            f'₹{val:.0f}K', va='center', fontsize=8.5)
ax.set_title('Revenue by Product Category')
ax.set_xlabel('Revenue (₹ Thousands)')
ax.axvline(cat_rev.mean()/1000, color=GRAY, linestyle='--',
           linewidth=1, label=f"Avg: ₹{cat_rev.mean()/1000:.0f}K")
ax.legend(fontsize=9); ax.set_xlim(0, cat_rev.max()/1000*1.25)
plt.tight_layout()
plt.savefig('visuals/03_category_revenue.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 3: Category revenue")

# ── Chart 4: Payment Method Split (donut) ─────────────────────────────────────
pay = delivered['payment_method'].value_counts()
fig, ax = plt.subplots(figsize=(7,5))
colors_p = [BLUE, GREEN, ORANGE, RED, PURPLE, GRAY]
ax.pie(pay.values, colors=colors_p[:len(pay)], startangle=90,
       wedgeprops=dict(width=0.5, edgecolor='white', linewidth=2),
       autopct='%1.1f%%', pctdistance=0.75, textprops={'fontsize':8})
ax.set_title('Payment Method Distribution')
ax.legend(handles=[mpatches.Patch(facecolor=colors_p[i], label=s)
                   for i,s in enumerate(pay.index)],
          loc='lower center', bbox_to_anchor=(0.5,-0.08), ncol=3, fontsize=8)
plt.tight_layout()
plt.savefig('visuals/04_payment_method_split.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 4: Payment method split")

# ── Chart 5: City Revenue ─────────────────────────────────────────────────────
city_rev = (delivered.groupby('delivery_city')['final_amount']
            .agg(['sum','count']).sort_values('sum', ascending=True))
fig, ax = plt.subplots(figsize=(9,5))
bars = ax.barh(city_rev.index, city_rev['sum']/1000,
               color=BLUE, edgecolor='white')
for bar, val, cnt in zip(bars, city_rev['sum']/1000, city_rev['count']):
    ax.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2,
            f'₹{val:.0f}K ({cnt} orders)', va='center', fontsize=8.5)
ax.set_title('Revenue by City')
ax.set_xlabel('Revenue (₹ Thousands)')
ax.set_xlim(0, city_rev['sum'].max()/1000*1.3)
plt.tight_layout()
plt.savefig('visuals/05_city_revenue.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 5: City revenue")

# ── Chart 6: Delivery Performance ────────────────────────────────────────────
del_status = deliveries['delivery_status'].value_counts()
del_days   = deliveries.groupby('delivery_days')['delivery_id'].count()
fig, axes  = plt.subplots(1,2, figsize=(12,4))
ax = axes[0]
bars = ax.bar(del_status.index, del_status.values,
              color=[GREEN, ORANGE], edgecolor='white', width=0.5)
for bar, val in zip(bars, del_status.values):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+5,
            f'{val:,}\n({val/len(deliveries):.1%})',
            ha='center', fontsize=10, fontweight='bold')
ax.set_title('Delivery Status (On-time vs Delayed)')
ax.set_ylabel('Number of Deliveries'); ax.set_ylim(0, del_status.max()*1.2)
ax = axes[1]
ax.bar(del_days.index, del_days.values, color=BLUE, edgecolor='white')
ax.axvline(deliveries['delivery_days'].mean(), color=RED, linestyle='--',
           linewidth=1.5, label=f"Avg: {deliveries['delivery_days'].mean():.1f} days")
ax.set_title('Delivery Days Distribution')
ax.set_xlabel('Days'); ax.set_ylabel('Deliveries'); ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig('visuals/06_delivery_performance.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 6: Delivery performance")

# ── Chart 7: Top 10 Sellers ───────────────────────────────────────────────────
seller_rev = (
    order_items.merge(products[['product_id','seller_id']], on='product_id')
    .merge(orders[['order_id','order_status']], on='order_id')
    .query("order_status=='delivered'")
    .groupby('seller_id')['subtotal'].sum()
    .reset_index()
    .nlargest(10, 'subtotal')
    .sort_values('subtotal')
)
fig, ax = plt.subplots(figsize=(9,5))
bars = ax.barh(seller_rev['seller_id'], seller_rev['subtotal']/1000,
               color=BLUE, edgecolor='white')
for bar, val in zip(bars, seller_rev['subtotal']/1000):
    ax.text(bar.get_width()+0.2, bar.get_y()+bar.get_height()/2,
            f'₹{val:.0f}K', va='center', fontsize=8.5)
ax.set_title('Top 10 Sellers by Revenue')
ax.set_xlabel('Revenue (₹ Thousands)')
plt.tight_layout()
plt.savefig('visuals/07_top_sellers.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 7: Top sellers")

# ── Chart 8: Coupon Usage vs Non-coupon ───────────────────────────────────────
coup_comp = pd.DataFrame({
    'Type':    ['With Coupon', 'Without Coupon'],
    'Avg Order': [delivered[delivered['coupon_id'].notna()]['final_amount'].mean(),
                  delivered[delivered['coupon_id'].isna()]['final_amount'].mean()],
    'Count':   [delivered['coupon_id'].notna().sum(),
                delivered['coupon_id'].isna().sum()],
})
fig, ax = plt.subplots(figsize=(7,4))
bars = ax.bar(coup_comp['Type'], coup_comp['Avg Order'],
              color=[GREEN, BLUE], edgecolor='white', width=0.5)
for bar, val, cnt in zip(bars, coup_comp['Avg Order'], coup_comp['Count']):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+2,
            f'₹{val:.0f}\n({cnt:,} orders)', ha='center', fontsize=10, fontweight='bold')
ax.set_title('Avg Order Value: Coupon vs Non-Coupon Orders')
ax.set_ylabel('Average Order Value (₹)')
ax.set_ylim(0, max(coup_comp['Avg Order'])*1.25)
plt.tight_layout()
plt.savefig('visuals/08_coupon_vs_noncoupon.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 8: Coupon vs non-coupon")

# ── Chart 9: Order Value Distribution ────────────────────────────────────────
fig, ax = plt.subplots(figsize=(10,4))
ax.hist(delivered['final_amount'], bins=50, color=BLUE, edgecolor='white', alpha=0.8)
ax.axvline(delivered['final_amount'].mean(), color=RED, linestyle='--',
           linewidth=2, label=f"Mean: ₹{delivered['final_amount'].mean():.0f}")
ax.axvline(delivered['final_amount'].median(), color=GREEN, linestyle='--',
           linewidth=2, label=f"Median: ₹{delivered['final_amount'].median():.0f}")
ax.set_title('Order Value Distribution (Delivered Orders)')
ax.set_xlabel('Order Value (₹)'); ax.set_ylabel('Frequency')
ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig('visuals/09_order_value_distribution.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 9: Order value distribution")

# ── Chart 10: Membership Tier Revenue ─────────────────────────────────────────
tier_data = (
    delivered.merge(customers[['customer_id','membership_tier']], on='customer_id')
    .groupby('membership_tier')
    .agg(revenue=('final_amount','sum'), orders=('order_id','count'),
         avg_order=('final_amount','mean'))
    .reindex(['Platinum','Gold','Silver','Bronze'])
)
fig, axes = plt.subplots(1,2, figsize=(12,4))
colors_t = [PURPLE, GREEN, BLUE, ORANGE]
ax = axes[0]
bars = ax.bar(tier_data.index, tier_data['revenue']/1000, color=colors_t, edgecolor='white')
for bar, val in zip(bars, tier_data['revenue']/1000):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.5,
            f'₹{val:.0f}K', ha='center', fontsize=9, fontweight='bold')
ax.set_title('Total Revenue by Membership Tier')
ax.set_ylabel('Revenue (₹ Thousands)')
ax = axes[1]
bars = ax.bar(tier_data.index, tier_data['avg_order'], color=colors_t, edgecolor='white')
for bar, val in zip(bars, tier_data['avg_order']):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+1,
            f'₹{val:.0f}', ha='center', fontsize=9, fontweight='bold')
ax.set_title('Avg Order Value by Membership Tier')
ax.set_ylabel('Avg Order Value (₹)')
plt.suptitle('Membership Tier Analysis', fontsize=13, fontweight='bold')
plt.tight_layout()
plt.savefig('visuals/10_membership_tier_analysis.png', dpi=150, bbox_inches='tight')
plt.close()
print("  ✔ Chart 10: Membership tier analysis")

print(f"\n✅ All 10 charts saved → visuals/")
print("▶  Run 06_kpi_report.py next.\n")
