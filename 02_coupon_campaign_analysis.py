"""
02_coupon_campaign_analysis.py
-------------------------------
Coupon Campaign Performance Analysis

Analyses all 10 coupon campaigns to understand:
  - Which coupons drive the most usage and revenue
  - Campaign ROI (discount given vs revenue generated)
  - Customer response patterns to different coupon types
  - Optimal discount strategy recommendations

Author : Alapati Kavya Chowdary
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

RED   = '#DC2626'; GREEN  = '#16A34A'; BLUE   = '#2563EB'
ORANGE= '#EA580C'; GRAY   = '#6B7280'; PURPLE = '#7C3AED'
BG    = '#F9FAFB'

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'axes.spines.top': False,
    'axes.spines.right': False, 'axes.facecolor': BG,
    'figure.facecolor': 'white', 'axes.titlesize': 12,
    'axes.titleweight': 'bold',
})

orders  = pd.read_csv('data/orders.csv')
coupons = pd.read_csv('data/coupons.csv')

print("=" * 65)
print("  COUPON CAMPAIGN PERFORMANCE ANALYSIS")
print("=" * 65)

# ── Overall Coupon Stats ──────────────────────────────────────────────────────
coupon_orders = orders[orders['coupon_id'].notna()]
no_coupon     = orders[orders['coupon_id'].isna()]

print(f"\n── OVERALL COUPON USAGE ─────────────────────────────────────")
print(f"  Orders with coupon     : {len(coupon_orders):,} ({len(coupon_orders)/len(orders):.1%})")
print(f"  Orders without coupon  : {len(no_coupon):,} ({len(no_coupon)/len(orders):.1%})")
print(f"  Avg order WITH coupon  : ₹{coupon_orders['final_amount'].mean():,.2f}")
print(f"  Avg order WITHOUT      : ₹{no_coupon['final_amount'].mean():,.2f}")
print(f"  Total discounts given  : ₹{orders['discount_amount'].sum():,.2f}")

# ── Per-Coupon Analysis ───────────────────────────────────────────────────────
coupon_stats = (
    orders[orders['coupon_id'].notna()]
    .groupby('coupon_id')
    .agg(
        times_used     = ('order_id','count'),
        total_revenue  = ('final_amount','sum'),
        avg_order_val  = ('final_amount','mean'),
        total_discount = ('discount_amount','sum'),
        delivery_rate  = ('order_status', lambda x: (x=='delivered').mean()),
    )
    .reset_index()
    .merge(coupons[['coupon_id','coupon_code','discount_value','discount_type']], on='coupon_id')
    .sort_values('times_used', ascending=False)
)
coupon_stats['roi'] = (
    (coupon_stats['total_revenue'] / coupon_stats['total_discount']).round(2)
)
coupon_stats['usage_rate'] = coupon_stats['times_used'] / len(orders) * 100

print(f"\n── PER-COUPON PERFORMANCE ───────────────────────────────────")
display_cols = ['coupon_code','times_used','usage_rate','total_revenue',
                'total_discount','avg_order_val','roi','delivery_rate']
print(coupon_stats[display_cols].assign(
    usage_rate=coupon_stats['usage_rate'].map('{:.1f}%'.format),
    total_revenue=coupon_stats['total_revenue'].map('₹{:,.0f}'.format),
    total_discount=coupon_stats['total_discount'].map('₹{:,.0f}'.format),
    avg_order_val=coupon_stats['avg_order_val'].map('₹{:.0f}'.format),
    delivery_rate=coupon_stats['delivery_rate'].map('{:.1%}'.format),
).to_string(index=False))

# ── Monthly Coupon Usage Trend ────────────────────────────────────────────────
month_order = ['Jan','Feb','Mar','Apr','May','Jun',
               'Jul','Aug','Sep','Oct','Nov','Dec']
monthly_coupon = (
    orders[orders['coupon_id'].notna()]
    .groupby('order_month')['order_id'].count()
    .reindex(month_order).fillna(0)
)
monthly_total = orders.groupby('order_month')['order_id'].count().reindex(month_order).fillna(0)
monthly_rate  = (monthly_coupon / monthly_total * 100).fillna(0)

print(f"\n── MONTHLY COUPON USAGE RATE ────────────────────────────────")
for m, rate in monthly_rate.items():
    bar = '█' * int(rate / 2)
    print(f"  {m:>3}  {bar:<25}  {rate:.1f}%")

# ── Discount Type Comparison ──────────────────────────────────────────────────
disc_type = (
    orders[orders['coupon_id'].notna()]
    .merge(coupons[['coupon_id','discount_type']], on='coupon_id')
    .groupby('discount_type')
    .agg(
        orders=('order_id','count'),
        avg_order=('final_amount','mean'),
        avg_discount=('discount_amount','mean'),
        delivery_rate=('order_status', lambda x: (x=='delivered').mean())
    )
)
print(f"\n── PERCENTAGE vs FLAT DISCOUNT COMPARISON ───────────────────")
print(disc_type.assign(
    avg_order=disc_type['avg_order'].map('₹{:.0f}'.format),
    avg_discount=disc_type['avg_discount'].map('₹{:.0f}'.format),
    delivery_rate=disc_type['delivery_rate'].map('{:.1%}'.format)
).to_string())

# ── Key Insights ──────────────────────────────────────────────────────────────
best_roi    = coupon_stats.loc[coupon_stats['roi'].idxmax(), 'coupon_code']
most_used   = coupon_stats.loc[coupon_stats['times_used'].idxmax(), 'coupon_code']
best_rev    = coupon_stats.loc[coupon_stats['total_revenue'].idxmax(), 'coupon_code']

print(f"\n── KEY INSIGHTS ─────────────────────────────────────────────")
print(f"  Best ROI coupon        : {best_roi}")
print(f"  Most used coupon       : {most_used}")
print(f"  Highest revenue coupon : {best_rev}")
print(f"  Coupon orders avg      : ₹{coupon_orders['final_amount'].mean():.0f} "
      f"vs ₹{no_coupon['final_amount'].mean():.0f} (no coupon)")

# ── Visualisations ────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Plot 1 — Coupon Usage by Code
ax = axes[0,0]
bars = ax.barh(coupon_stats['coupon_code'], coupon_stats['times_used'],
               color=BLUE, edgecolor='white')
for bar, val in zip(bars, coupon_stats['times_used']):
    ax.text(bar.get_width()+1, bar.get_y()+bar.get_height()/2,
            str(val), va='center', fontsize=8)
ax.set_title('Coupon Usage Count'); ax.set_xlabel('Times Used')

# Plot 2 — Revenue Generated per Coupon
ax = axes[0,1]
colors_r = [GREEN if v > coupon_stats['total_revenue'].mean() else BLUE
            for v in coupon_stats['total_revenue']]
bars = ax.barh(coupon_stats['coupon_code'], coupon_stats['total_revenue']/1000,
               color=colors_r, edgecolor='white')
for bar, val in zip(bars, coupon_stats['total_revenue']/1000):
    ax.text(bar.get_width()+0.5, bar.get_y()+bar.get_height()/2,
            f'₹{val:.0f}K', va='center', fontsize=8)
ax.set_title('Revenue Generated per Coupon (₹K)'); ax.set_xlabel('Revenue (₹ Thousands)')

# Plot 3 — Monthly Coupon Usage Rate
ax = axes[1,0]
ax.plot(monthly_rate.index, monthly_rate.values, color=BLUE,
        marker='o', linewidth=2, markersize=6)
ax.fill_between(monthly_rate.index, monthly_rate.values, alpha=0.15, color=BLUE)
ax.axhline(monthly_rate.mean(), color=RED, linestyle='--',
           linewidth=1, label=f'Avg: {monthly_rate.mean():.1f}%')
ax.set_title('Monthly Coupon Usage Rate (%)'); ax.set_ylabel('%')
ax.legend(fontsize=9); ax.tick_params(axis='x', rotation=45)

# Plot 4 — Discount Given vs Revenue ROI
ax = axes[1,1]
scatter = ax.scatter(coupon_stats['total_discount']/1000,
                     coupon_stats['total_revenue']/1000,
                     s=coupon_stats['times_used']*3,
                     c=[GREEN if r>5 else ORANGE if r>3 else RED
                        for r in coupon_stats['roi']],
                     alpha=0.8, edgecolors='white')
for _, row in coupon_stats.iterrows():
    ax.annotate(row['coupon_code'],
                (row['total_discount']/1000, row['total_revenue']/1000),
                fontsize=7, ha='left', va='bottom')
ax.set_title('Discount Given vs Revenue Generated')
ax.set_xlabel('Total Discount (₹K)'); ax.set_ylabel('Revenue Generated (₹K)')

plt.suptitle('Coupon Campaign Performance Analysis', fontsize=14, fontweight='bold', y=1.01)
plt.tight_layout()
plt.savefig('visuals/01_coupon_campaign_analysis.png', dpi=150, bbox_inches='tight')
plt.close()

# Save report
coupon_stats.to_csv('reports/coupon_campaign_report.csv', index=False)
print(f"\n✅ Coupon campaign chart → visuals/01_coupon_campaign_analysis.png")
print(f"✅ Coupon report        → reports/coupon_campaign_report.csv")
print("▶  Run 03_customer_engagement.py next.\n")
