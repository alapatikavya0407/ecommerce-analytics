"""
04_sql_analysis.py
-------------------
10 Business-Critical SQL Queries on E-Commerce Dataset
Using SQLite — mirrors BigQuery / Cloud SQL syntax

Author : Alapati Kavya Chowdary
"""

import sqlite3
import pandas as pd

conn = sqlite3.connect(':memory:')

# Load all tables into SQLite
for table in ['orders','order_items','customers','products','sellers','coupons','deliveries']:
    pd.read_csv(f'data/{table}.csv').to_sql(table, conn, index=False, if_exists='replace')

print("=" * 65)
print("  SQL ANALYSIS — E-COMMERCE GROCERY STORE")
print("  (SQLite — mirrors BigQuery / Cloud SQL syntax)")
print("=" * 65)

def run_query(title, sql, top_n=None):
    result = pd.read_sql_query(sql, conn)
    if top_n:
        result = result.head(top_n)
    print(f"\n{'─'*65}")
    print(f"  {title}")
    print('─'*65)
    print(result.to_string(index=False))
    return result

run_query("QUERY 1: Overall Business KPIs", """
    SELECT
        COUNT(DISTINCT o.order_id)                          AS total_orders,
        COUNT(DISTINCT o.customer_id)                       AS unique_customers,
        ROUND(SUM(CASE WHEN o.order_status='delivered'
                  THEN o.final_amount END), 2)              AS total_revenue,
        ROUND(AVG(o.final_amount), 2)                       AS avg_order_value,
        ROUND(AVG(CASE WHEN o.order_status='delivered'
                  THEN 1.0 ELSE 0 END)*100, 2)              AS delivery_rate_pct,
        ROUND(SUM(o.discount_amount), 2)                    AS total_discounts,
        ROUND(AVG(CASE WHEN o.coupon_id IS NOT NULL
                  THEN 1.0 ELSE 0 END)*100, 2)              AS coupon_usage_pct
    FROM orders o
""")

run_query("QUERY 2: Monthly Revenue & Order Trends", """
    SELECT
        order_month,
        COUNT(order_id)                                     AS total_orders,
        SUM(CASE WHEN order_status='delivered'
            THEN final_amount END)                          AS revenue,
        ROUND(AVG(final_amount), 2)                         AS avg_order_value,
        SUM(CASE WHEN order_status='cancelled'
            THEN 1 ELSE 0 END)                              AS cancellations
    FROM orders
    GROUP BY order_month
    ORDER BY MIN(order_date)
""")

run_query("QUERY 3: Product Category Revenue Analysis", """
    SELECT
        p.category,
        COUNT(DISTINCT oi.order_id)                         AS orders,
        SUM(oi.quantity)                                    AS units_sold,
        ROUND(SUM(oi.subtotal), 2)                          AS total_revenue,
        ROUND(AVG(oi.unit_price), 2)                        AS avg_unit_price,
        COUNT(DISTINCT p.product_id)                        AS products_in_category
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY p.category
    ORDER BY total_revenue DESC
""")

run_query("QUERY 4: Coupon Campaign Performance", """
    SELECT
        c.coupon_code,
        c.discount_type,
        c.discount_value,
        COUNT(o.order_id)                                   AS times_used,
        ROUND(SUM(o.discount_amount), 2)                    AS total_discount_given,
        ROUND(SUM(o.final_amount), 2)                       AS revenue_generated,
        ROUND(AVG(o.final_amount), 2)                       AS avg_order_value,
        ROUND(SUM(o.final_amount)/
              NULLIF(SUM(o.discount_amount),0), 2)          AS revenue_per_discount_rupee
    FROM orders o
    JOIN coupons c ON o.coupon_id = c.coupon_id
    GROUP BY c.coupon_code, c.discount_type, c.discount_value
    ORDER BY times_used DESC
""")

run_query("QUERY 5: Customer Lifetime Value — Top 10", """
    SELECT
        o.customer_id,
        c.city,
        c.membership_tier,
        COUNT(o.order_id)                                   AS total_orders,
        ROUND(SUM(o.final_amount), 2)                       AS lifetime_value,
        ROUND(AVG(o.final_amount), 2)                       AS avg_order_value,
        MAX(o.order_date)                                   AS last_order_date
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered'
    GROUP BY o.customer_id, c.city, c.membership_tier
    ORDER BY lifetime_value DESC
    LIMIT 10
""")

run_query("QUERY 6: Delivery Performance Analysis", """
    SELECT
        d.delivery_status,
        COUNT(*)                                            AS deliveries,
        ROUND(AVG(d.delivery_days), 1)                      AS avg_delivery_days,
        ROUND(AVG(d.delivery_rating), 2)                    AS avg_rating,
        ROUND(COUNT(*) * 100.0 /
              (SELECT COUNT(*) FROM deliveries), 2)         AS pct_of_total
    FROM deliveries d
    GROUP BY d.delivery_status
    ORDER BY deliveries DESC
""")

run_query("QUERY 7: Seller Performance Ranking", """
    SELECT
        s.seller_id,
        s.seller_name,
        s.city,
        s.rating                                            AS seller_rating,
        COUNT(DISTINCT p.product_id)                        AS products_listed,
        COUNT(DISTINCT oi.order_id)                         AS orders_fulfilled,
        ROUND(SUM(oi.subtotal), 2)                          AS total_revenue
    FROM sellers s
    JOIN products p ON s.seller_id = p.seller_id
    JOIN order_items oi ON p.product_id = oi.product_id
    JOIN orders o ON oi.order_id = o.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY s.seller_id, s.seller_name, s.city, s.rating
    ORDER BY total_revenue DESC
    LIMIT 10
""")

run_query("QUERY 8: Payment Method Revenue Split", """
    SELECT
        payment_method,
        COUNT(*)                                            AS orders,
        ROUND(COUNT(*)*100.0/(SELECT COUNT(*) FROM orders),2) AS order_pct,
        ROUND(SUM(final_amount),2)                          AS total_revenue,
        ROUND(AVG(final_amount),2)                          AS avg_order_value
    FROM orders
    WHERE order_status = 'delivered'
    GROUP BY payment_method
    ORDER BY orders DESC
""")

run_query("QUERY 9: Cart Abandonment & Cancellation Analysis", """
    SELECT
        order_status,
        COUNT(*)                                            AS orders,
        ROUND(AVG(order_total),2)                           AS avg_order_total,
        ROUND(AVG(discount_amount),2)                       AS avg_discount,
        SUM(CASE WHEN coupon_id IS NOT NULL THEN 1 ELSE 0 END) AS coupon_used
    FROM orders
    GROUP BY order_status
    ORDER BY orders DESC
""")

rec = run_query("QUERY 10: City-wise Revenue & Customer Insights", """
    SELECT
        o.delivery_city                                     AS city,
        COUNT(DISTINCT o.customer_id)                       AS unique_customers,
        COUNT(o.order_id)                                   AS total_orders,
        ROUND(SUM(o.final_amount),2)                        AS total_revenue,
        ROUND(AVG(o.final_amount),2)                        AS avg_order_value,
        ROUND(AVG(CASE WHEN o.coupon_id IS NOT NULL
                  THEN 1.0 ELSE 0 END)*100, 1)              AS coupon_usage_pct
    FROM orders o
    WHERE o.order_status = 'delivered'
    GROUP BY o.delivery_city
    ORDER BY total_revenue DESC
""")

rec.to_csv('reports/city_revenue_report.csv', index=False)
print(f"\n{'─'*65}")
print("✅ SQL analysis complete.")
print("✅ City revenue report → reports/city_revenue_report.csv")
print("▶  Run 05_visualizations.py next.\n")
conn.close()
