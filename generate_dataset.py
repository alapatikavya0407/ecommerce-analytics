"""
generate_dataset.py
--------------------
Generates a realistic synthetic E-Commerce Grocery Store dataset
with 4 user roles: Customers, Sellers, Delivery Personnel, IT Admins.

Tables generated:
  - customers.csv       (500 customers)
  - sellers.csv         (50 sellers)
  - products.csv        (200 products)
  - orders.csv          (5,000+ orders)
  - order_items.csv     (order line items)
  - coupons.csv         (coupon campaigns)
  - deliveries.csv      (delivery records)

Run this once before any analysis scripts.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

np.random.seed(42)

# ── 1. Customers ──────────────────────────────────────────────────────────────
N_CUSTOMERS = 500
customer_ids = [f"CUST{str(i).zfill(4)}" for i in range(1, N_CUSTOMERS+1)]

cities = ['Mumbai','Delhi','Bangalore','Hyderabad','Chennai',
          'Pune','Kolkata','Ahmedabad','Jaipur','Lucknow']

customers = pd.DataFrame({
    'customer_id':      customer_ids,
    'age':              np.random.randint(18, 65, N_CUSTOMERS),
    'gender':           np.random.choice(['Male','Female'], N_CUSTOMERS, p=[0.52,0.48]),
    'city':             np.random.choice(cities, N_CUSTOMERS),
    'registered_date':  pd.date_range('2022-01-01', periods=N_CUSTOMERS, freq='12h').strftime('%Y-%m-%d'),
    'membership_tier':  np.random.choice(['Bronze','Silver','Gold','Platinum'],
                                          N_CUSTOMERS, p=[0.45,0.30,0.17,0.08]),
})
customers.to_csv('data/customers.csv', index=False)
print(f"✅ customers.csv       : {len(customers):,} rows")

# ── 2. Sellers ────────────────────────────────────────────────────────────────
N_SELLERS = 50
sellers = pd.DataFrame({
    'seller_id':    [f"SELL{str(i).zfill(3)}" for i in range(1, N_SELLERS+1)],
    'seller_name':  [f"Seller_{i}" for i in range(1, N_SELLERS+1)],
    'city':         np.random.choice(cities, N_SELLERS),
    'rating':       np.round(np.random.uniform(3.0, 5.0, N_SELLERS), 1),
    'joined_date':  pd.date_range('2021-01-01', periods=N_SELLERS, freq='7d').strftime('%Y-%m-%d'),
    'is_active':    np.random.choice([1, 0], N_SELLERS, p=[0.88, 0.12]),
})
sellers.to_csv('data/sellers.csv', index=False)
print(f"✅ sellers.csv         : {len(sellers):,} rows")

# ── 3. Products ───────────────────────────────────────────────────────────────
N_PRODUCTS = 200
categories = ['Fruits & Vegetables','Dairy & Eggs','Beverages',
              'Snacks','Bakery','Meat & Seafood','Grains & Pulses',
              'Frozen Foods','Personal Care','Household']

cat_prices = {
    'Fruits & Vegetables': (10, 150),
    'Dairy & Eggs':        (20, 200),
    'Beverages':           (30, 300),
    'Snacks':              (20, 250),
    'Bakery':              (25, 180),
    'Meat & Seafood':      (100, 600),
    'Grains & Pulses':     (40, 250),
    'Frozen Foods':        (80, 400),
    'Personal Care':       (50, 500),
    'Household':           (30, 600),
}

product_cats = np.random.choice(categories, N_PRODUCTS,
    p=[0.18,0.12,0.10,0.10,0.08,0.08,0.10,0.07,0.09,0.08])

prices = []
for cat in product_cats:
    lo, hi = cat_prices[cat]
    prices.append(round(np.random.uniform(lo, hi), 2))

products = pd.DataFrame({
    'product_id':   [f"PROD{str(i).zfill(4)}" for i in range(1, N_PRODUCTS+1)],
    'product_name': [f"Product_{i}" for i in range(1, N_PRODUCTS+1)],
    'category':     product_cats,
    'price':        prices,
    'seller_id':    np.random.choice(sellers['seller_id'], N_PRODUCTS),
    'stock_qty':    np.random.randint(0, 500, N_PRODUCTS),
    'is_active':    np.random.choice([1,0], N_PRODUCTS, p=[0.92,0.08]),
})
products.to_csv('data/products.csv', index=False)
print(f"✅ products.csv        : {len(products):,} rows")

# ── 4. Coupons ────────────────────────────────────────────────────────────────
coupons_data = [
    ('COUP001','SAVE10',   10, 'percentage', 200,  '2023-01-01','2023-12-31', 1),
    ('COUP002','FLAT50',   50, 'flat',       300,  '2023-03-01','2023-06-30', 1),
    ('COUP003','WELCOME20',20, 'percentage', 100,  '2023-01-01','2024-12-31', 1),
    ('COUP004','SUMMER15', 15, 'percentage', 250,  '2023-05-01','2023-08-31', 1),
    ('COUP005','BIGBUY100',100,'flat',       500,  '2023-06-01','2023-09-30', 1),
    ('COUP006','DAIRY5',    5, 'percentage', 150,  '2023-01-01','2023-12-31', 1),
    ('COUP007','FESTIVE25', 25,'percentage', 400,  '2023-10-01','2023-11-30', 1),
    ('COUP008','NEWUSER30', 30,'percentage', 0,    '2023-01-01','2024-12-31', 1),
    ('COUP009','WEEKEND10', 10,'flat',       200,  '2023-01-01','2023-12-31', 1),
    ('COUP010','PREMIUM50', 50,'flat',       300,  '2023-01-01','2024-12-31', 1),
]
coupons = pd.DataFrame(coupons_data,
    columns=['coupon_id','coupon_code','discount_value','discount_type',
             'min_order_value','valid_from','valid_to','is_active'])
coupons.to_csv('data/coupons.csv', index=False)
print(f"✅ coupons.csv         : {len(coupons):,} rows")

# ── 5. Orders ─────────────────────────────────────────────────────────────────
N_ORDERS = 5000
start_date = datetime(2023, 1, 1)
end_date   = datetime(2023, 12, 31)

order_dates = [start_date + timedelta(
    seconds=np.random.randint(0, int((end_date-start_date).total_seconds()))
) for _ in range(N_ORDERS)]
order_dates.sort()

statuses = np.random.choice(
    ['delivered','cancelled','returned','processing'],
    N_ORDERS, p=[0.78, 0.10, 0.07, 0.05]
)

# Coupon usage — 35% orders use a coupon
coupon_used = np.random.choice([None]+list(coupons['coupon_id']),
    N_ORDERS, p=[0.65]+[0.035]*10)

order_totals = np.random.exponential(350, N_ORDERS).clip(50, 3000).round(2)

# Apply coupon discounts
discount_amounts = []
final_amounts    = []
for i, (total, coup) in enumerate(zip(order_totals, coupon_used)):
    if coup is None:
        discount_amounts.append(0)
        final_amounts.append(total)
    else:
        row = coupons[coupons['coupon_id']==coup].iloc[0]
        if total >= row['min_order_value']:
            if row['discount_type'] == 'percentage':
                disc = round(total * row['discount_value'] / 100, 2)
            else:
                disc = float(row['discount_value'])
            discount_amounts.append(min(disc, total))
            final_amounts.append(round(total - min(disc, total), 2))
        else:
            discount_amounts.append(0)
            final_amounts.append(total)
            coupon_used[i] = None

payment_methods = np.random.choice(
    ['UPI','Credit Card','Debit Card','Net Banking','Cash on Delivery','Wallet'],
    N_ORDERS, p=[0.35,0.20,0.18,0.10,0.12,0.05]
)

orders = pd.DataFrame({
    'order_id':         [f"ORD{str(i).zfill(5)}" for i in range(1, N_ORDERS+1)],
    'customer_id':      np.random.choice(customer_ids, N_ORDERS),
    'order_date':       [d.strftime('%Y-%m-%d') for d in order_dates],
    'order_month':      [d.strftime('%b') for d in order_dates],
    'order_quarter':    [f"Q{(d.month-1)//3+1}" for d in order_dates],
    'order_status':     statuses,
    'coupon_id':        coupon_used,
    'order_total':      order_totals,
    'discount_amount':  discount_amounts,
    'final_amount':     final_amounts,
    'payment_method':   payment_methods,
    'delivery_city':    np.random.choice(cities, N_ORDERS),
})
orders.to_csv('data/orders.csv', index=False)
print(f"✅ orders.csv          : {len(orders):,} rows")

# ── 6. Order Items ────────────────────────────────────────────────────────────
order_items_list = []
for order_id in orders['order_id']:
    n_items = np.random.randint(1, 7)
    prods   = np.random.choice(products['product_id'], n_items, replace=False)
    for prod_id in prods:
        price = float(products[products['product_id']==prod_id]['price'].values[0])
        qty   = np.random.randint(1, 5)
        order_items_list.append({
            'order_id':   order_id,
            'product_id': prod_id,
            'quantity':   qty,
            'unit_price': price,
            'subtotal':   round(price * qty, 2),
        })

order_items = pd.DataFrame(order_items_list)
order_items.to_csv('data/order_items.csv', index=False)
print(f"✅ order_items.csv     : {len(order_items):,} rows")

# ── 7. Deliveries ─────────────────────────────────────────────────────────────
delivered_orders = orders[orders['order_status']=='delivered']['order_id']
delivery_personnel = [f"DEL{str(i).zfill(3)}" for i in range(1, 51)]

deliveries = pd.DataFrame({
    'delivery_id':       [f"DEL{str(i).zfill(5)}" for i in range(1, len(delivered_orders)+1)],
    'order_id':          delivered_orders.values,
    'personnel_id':      np.random.choice(delivery_personnel, len(delivered_orders)),
    'assigned_date':     orders[orders['order_status']=='delivered']['order_date'].values,
    'delivery_days':     np.random.choice([1,2,3,4,5,6,7],
                             len(delivered_orders), p=[0.15,0.30,0.25,0.15,0.08,0.04,0.03]),
    'delivery_rating':   np.random.choice([1,2,3,4,5],
                             len(delivered_orders), p=[0.03,0.05,0.12,0.35,0.45]),
    'delivery_status':   np.random.choice(['on_time','delayed'],
                             len(delivered_orders), p=[0.78,0.22]),
})
deliveries.to_csv('data/deliveries.csv', index=False)
print(f"✅ deliveries.csv      : {len(deliveries):,} rows")

print(f"\n🎯 Dataset generation complete!")
print(f"   Total orders   : {N_ORDERS:,}")
print(f"   Total revenue  : ₹{sum(final_amounts):,.2f}")
print(f"   Coupon usage   : {sum(1 for c in coupon_used if c)/N_ORDERS:.1%}")
print(f"   Delivered      : {(orders['order_status']=='delivered').mean():.1%}")
