"""
06_kpi_report.py
-----------------
Generates a formatted Excel KPI Report with 4 sheets:
  1. Executive Summary
  2. Monthly Performance
  3. Category & Coupon Analysis
  4. Recommendations

Author : Alapati Kavya Chowdary
"""

import pandas as pd
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import warnings
warnings.filterwarnings('ignore')

orders      = pd.read_csv('data/orders.csv')
order_items = pd.read_csv('data/order_items.csv')
customers   = pd.read_csv('data/customers.csv')
products    = pd.read_csv('data/products.csv')
coupons     = pd.read_csv('data/coupons.csv')
deliveries  = pd.read_csv('data/deliveries.csv')

delivered = orders[orders['order_status']=='delivered']

NAVY  = PatternFill("solid", fgColor="1E3A5F")
BLUE  = PatternFill("solid", fgColor="2563EB")
LTBL  = PatternFill("solid", fgColor="EFF6FF")
GREEN = PatternFill("solid", fgColor="DCFCE7")
RED   = PatternFill("solid", fgColor="FEE2E2")
ORNG  = PatternFill("solid", fgColor="FEF3C7")
WHITE = PatternFill("solid", fgColor="FFFFFF")
ALT   = PatternFill("solid", fgColor="F1F5F9")

HF = Font(bold=True, color="FFFFFF", size=10)
BF = Font(bold=True, size=10)
NF = Font(size=10)
TF = Font(bold=True, size=13, color="1E3A5F")
thin = Side(style='thin', color='CCCCCC')
BD   = Border(left=thin, right=thin, top=thin, bottom=thin)
C = Alignment(horizontal='center', vertical='center')
L = Alignment(horizontal='left',   vertical='center', wrap_text=True)

def hdr(cell):
    cell.fill = NAVY; cell.font = HF; cell.alignment = C; cell.border = BD

def dat(cell, alt=False, bold=False, align=C, fill=None):
    cell.fill = fill or (ALT if alt else WHITE)
    cell.font = BF if bold else NF
    cell.alignment = align; cell.border = BD

def cw(ws, c, w):
    ws.column_dimensions[get_column_letter(c)].width = w

wb = Workbook()

# ═══════════════════════════════════════════════════
# SHEET 1: Executive Summary
# ═══════════════════════════════════════════════════
ws1 = wb.active; ws1.title = "Executive Summary"
ws1.sheet_view.showGridLines = False

ws1.merge_cells('A1:G1')
ws1['A1'] = 'E-COMMERCE GROCERY STORE — EXECUTIVE KPI DASHBOARD (2023)'
ws1['A1'].font = TF; ws1['A1'].alignment = C; ws1['A1'].fill = LTBL
ws1.row_dimensions[1].height = 30

ws1.merge_cells('A2:G2')
ws1['A2'] = 'Prepared by: Alapati Kavya Chowdary  |  Dataset: 5,000 orders | 500 customers | 200 products'
ws1['A2'].font = Font(italic=True, size=9, color="6B7280"); ws1['A2'].alignment = C

total_rev   = delivered['final_amount'].sum()
avg_order   = orders['final_amount'].mean()
del_rate    = (orders['order_status']=='delivered').mean()
cancel_rate = (orders['order_status']=='cancelled').mean()
coupon_rate = orders['coupon_id'].notna().mean()
total_disc  = orders['discount_amount'].sum()
on_time_rate= (deliveries['delivery_status']=='on_time').mean()
avg_del_days= deliveries['delivery_days'].mean()

for c, h in enumerate(['KPI','Value','Target','Status','Insight','Recommendation','Owner'],1):
    hdr(ws1.cell(row=4, column=c, value=h))

kpis = [
    ('Total Revenue (2023)',   f'₹{total_rev:,.0f}',   '₹1.5M+',
     '✅ Strong' if total_rev>1400000 else '⚠ Monitor',
     f'{len(delivered):,} orders successfully delivered',
     'Scale campaign spend in top revenue months (Aug–Oct)',
     'Marketing'),
    ('Average Order Value',    f'₹{avg_order:.0f}',    '₹350+',
     '✅ On Target' if avg_order>350 else '⚠ Below',
     f'Platinum members avg ₹{delivered.merge(customers[["customer_id","membership_tier"]],on="customer_id").groupby("membership_tier")["final_amount"].mean().get("Platinum",0):.0f} vs overall',
     'Introduce minimum order incentives to lift AOV',
     'Product Team'),
    ('Delivery Rate',          f'{del_rate:.1%}',      '> 80%',
     '✅ Strong' if del_rate>0.80 else '⚠ Low',
     f'{(orders["order_status"]=="delivered").sum():,} of {len(orders):,} orders delivered',
     'Investigate and reduce cancellation root causes',
     'Operations'),
    ('Cancellation Rate',      f'{cancel_rate:.1%}',   '< 10%',
     '✅ Good' if cancel_rate<0.10 else '🔴 High',
     'High cancellations indicate checkout friction or OOS',
     'Improve real-time inventory sync and payment UX',
     'Tech / Ops'),
    ('Coupon Usage Rate',      f'{coupon_rate:.1%}',   '30–40%',
     '✅ On Target' if 0.30<=coupon_rate<=0.40 else '⚠ Review',
     f'₹{total_disc:,.0f} total discounts given across all campaigns',
     'A/B test flat vs % discounts to optimise ROI',
     'Marketing'),
    ('On-Time Delivery Rate',  f'{on_time_rate:.1%}',  '> 80%',
     '✅ Good' if on_time_rate>0.80 else '⚠ Improve',
     f'Avg delivery time: {avg_del_days:.1f} days',
     'Focus on delayed cities; add delivery SLA tracking',
     'Logistics'),
]

for i, row_data in enumerate(kpis):
    r = i+5; alt = (i%2==1)
    sf = GREEN if '✅' in row_data[3] else RED if '🔴' in row_data[3] else ORNG
    for c, v in enumerate(row_data, 1):
        cell = ws1.cell(row=r, column=c, value=v)
        if c == 4: dat(cell, fill=sf, bold=True, align=C)
        else: dat(cell, alt=alt, bold=(c in [1,2]), align=L if c in [1,5,6] else C)
    ws1.row_dimensions[r].height = 30

for c, w in zip(range(1,8), [28,14,12,16,42,38,14]):
    cw(ws1, c, w)

# ═══════════════════════════════════════════════════
# SHEET 2: Monthly Performance
# ═══════════════════════════════════════════════════
ws2 = wb.create_sheet("Monthly Performance")
ws2.sheet_view.showGridLines = False
ws2.merge_cells('A1:G1')
ws2['A1'] = 'MONTHLY SALES PERFORMANCE (2023)'
ws2['A1'].font = TF; ws2['A1'].alignment = C; ws2['A1'].fill = LTBL
ws2.row_dimensions[1].height = 28

month_order = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
monthly = (
    orders.groupby('order_month')
    .agg(total_orders=('order_id','count'),
         revenue=('final_amount', lambda x: x[orders.loc[x.index,'order_status']=='delivered'].sum()),
         cancellations=('order_status', lambda x: (x=='cancelled').sum()),
         coupon_orders=('coupon_id', lambda x: x.notna().sum()),
         avg_order=('final_amount','mean'))
    .reindex(month_order).fillna(0)
    .reset_index()
)
monthly.columns = ['Month','Orders','Revenue','Cancellations','Coupon Orders','Avg Order']
avg_rev = monthly['Revenue'].mean()

for c, h in enumerate(['Month','Total Orders','Revenue (₹)','Cancellations',
                        'Coupon Orders','Avg Order Value','vs Avg Revenue'],1):
    hdr(ws2.cell(row=2, column=c, value=h))

for i, (_, row) in enumerate(monthly.iterrows()):
    r = i+3; alt = (i%2==1)
    vs = row['Revenue'] - avg_rev
    vals = [row['Month'], int(row['Orders']), round(row['Revenue'],0),
            int(row['Cancellations']), int(row['Coupon Orders']),
            round(row['Avg Order'],0),
            f"+₹{vs:,.0f}" if vs>=0 else f"-₹{abs(vs):,.0f}"]
    for c, v in enumerate(vals, 1):
        cell = ws2.cell(row=r, column=c, value=v)
        if c == 7:
            dat(cell, fill=GREEN if vs>=0 else RED, bold=True, align=C)
        else:
            dat(cell, alt=alt, bold=(c==1), align=L if c==1 else C)
    ws2.row_dimensions[r].height = 20

for c, w in zip(range(1,8), [10,14,16,16,14,18,16]):
    cw(ws2, c, w)

# ═══════════════════════════════════════════════════
# SHEET 3: Category & Coupon Analysis
# ═══════════════════════════════════════════════════
ws3 = wb.create_sheet("Category & Coupon Analysis")
ws3.sheet_view.showGridLines = False
ws3.merge_cells('A1:F1')
ws3['A1'] = 'PRODUCT CATEGORY & COUPON CAMPAIGN ANALYSIS'
ws3['A1'].font = TF; ws3['A1'].alignment = C; ws3['A1'].fill = LTBL
ws3.row_dimensions[1].height = 28

items_products = order_items.merge(products[['product_id','category']], on='product_id')
items_orders   = items_products.merge(orders[['order_id','order_status']], on='order_id')
cat_perf = (items_orders[items_orders['order_status']=='delivered']
            .groupby('category')['subtotal']
            .agg(['sum','count']).rename(columns={'sum':'revenue','count':'items'})
            .sort_values('revenue', ascending=False).reset_index())

ws3.cell(row=2, column=1, value='PRODUCT CATEGORY PERFORMANCE').font = BF
for c, h in enumerate(['Category','Revenue (₹)','Items Sold','Avg Item Revenue'],1):
    hdr(ws3.cell(row=3, column=c, value=h))
for i, (_, row) in enumerate(cat_perf.iterrows()):
    r = i+4; alt=(i%2==1)
    for c, v in enumerate([row['category'], round(row['revenue'],0),
                            int(row['items']), round(row['revenue']/row['items'],0)],1):
        dat(ws3.cell(row=r, column=c, value=v), alt=alt,
            align=L if c==1 else C)

# Coupon section
coup_row = 4 + len(cat_perf) + 2
ws3.cell(row=coup_row, column=1, value='COUPON CAMPAIGN PERFORMANCE').font = BF
for c, h in enumerate(['Coupon Code','Type','Times Used','Revenue (₹)',
                        'Discounts Given (₹)','ROI'],1):
    hdr(ws3.cell(row=coup_row+1, column=c, value=h))

coupon_stats = (
    orders[orders['coupon_id'].notna()]
    .groupby('coupon_id')
    .agg(used=('order_id','count'), revenue=('final_amount','sum'),
         discount=('discount_amount','sum'))
    .reset_index()
    .merge(coupons[['coupon_id','coupon_code','discount_type']], on='coupon_id')
    .sort_values('used', ascending=False)
)
coupon_stats['roi'] = (coupon_stats['revenue']/coupon_stats['discount']).round(2)

for i, (_, row) in enumerate(coupon_stats.iterrows()):
    r = coup_row+2+i; alt=(i%2==1)
    for c, v in enumerate([row['coupon_code'], row['discount_type'],
                            int(row['used']), round(row['revenue'],0),
                            round(row['discount'],0), row['roi']],1):
        cell = ws3.cell(row=r, column=c, value=v)
        if c==6:
            dat(cell, fill=GREEN if row['roi']>5 else ORNG if row['roi']>3 else RED,
                bold=True, align=C)
        else: dat(cell, alt=alt, align=L if c<=2 else C)

for c, w in zip(range(1,7), [26,14,12,16,18,10]):
    cw(ws3, c, w)

# ═══════════════════════════════════════════════════
# SHEET 4: Recommendations
# ═══════════════════════════════════════════════════
ws4 = wb.create_sheet("Recommendations")
ws4.sheet_view.showGridLines = False
ws4.merge_cells('A1:F1')
ws4['A1'] = 'BUSINESS RECOMMENDATIONS — E-COMMERCE GROCERY STORE'
ws4['A1'].font = TF; ws4['A1'].alignment = C; ws4['A1'].fill = LTBL
ws4.row_dimensions[1].height = 28

for c, h in enumerate(['Priority','Finding','Insight','Recommendation','Impact','Timeline'],1):
    hdr(ws4.cell(row=2, column=c, value=h))

recs = [
    ('P1 — Critical', 'UPI is top payment method (35%)',
     'Mobile-first customers dominate platform',
     'Introduce UPI-exclusive cashback offers; partner with PhonePe/GPay for co-marketing',
     'Est. +8–12% order volume from UPI segment', 'Immediate'),
    ('P1 — Critical', 'First 3 months show low coupon uptake',
     'Customers unaware of promotions early in year',
     'Launch onboarding coupon series (NEWUSER30) prominently at registration',
     'Est. +15% activation rate for new customers', '30 days'),
    ('P2 — High', 'Meat & Seafood and Frozen Foods have high avg price but fewer orders',
     'High-value categories under-promoted',
     'Create category-specific campaigns; bundle deals for premium categories',
     'Est. +10–15% revenue from premium categories', '60 days'),
    ('P2 — High', '22% of deliveries are delayed',
     'Delayed deliveries reduce repeat purchase rate',
     'Introduce real-time delivery tracking; set SLA alerts for orders >3 days',
     'Est. +5% improvement in customer retention', '90 days'),
    ('P3 — Medium', 'Platinum customers have highest AOV',
     'Top tier drives disproportionate revenue',
     'Create exclusive Platinum loyalty rewards; early access to new products',
     'Increase Platinum tier retention by ~20%', '90 days'),
    ('P3 — Medium', 'Cancellation rate needs monitoring',
     'Cancellations indicate OOS or UX friction',
     'Real-time inventory alerts; simplified cancellation flow with save offer',
     'Est. 2–3% reduction in cancellation rate', '6 months'),
]

for i, row_data in enumerate(recs):
    r = i+3; alt=(i%2==1)
    pf = RED if 'Critical' in row_data[0] else ORNG if 'High' in row_data[0] else ALT
    for c, v in enumerate(row_data, 1):
        cell = ws4.cell(row=r, column=c, value=v)
        if c==1: dat(cell, fill=pf, bold=True, align=C)
        else: dat(cell, alt=alt, align=L)
    ws4.row_dimensions[r].height = 50

for c, w in zip(range(1,7), [16,30,32,42,32,12]):
    cw(ws4, c, w)

wb.save('reports/ECommerce_KPI_Report.xlsx')
print("=" * 60)
print("  KPI REPORT GENERATED SUCCESSFULLY")
print("=" * 60)
print("✅ Excel report → reports/ECommerce_KPI_Report.xlsx")
print("\n  Sheets:")
print("    1. Executive Summary      — 6 KPIs with RAG status")
print("    2. Monthly Performance    — month-by-month revenue")
print("    3. Category & Coupon      — product + campaign analysis")
print("    4. Recommendations        — 6 prioritised actions")
print("\n✅ Project complete! All outputs in reports/ and visuals/\n")
