"""
Generates synthetic but realistic retail data: products, warehouses,
current stock levels, and ~120 days of daily sales history with
trend + weekly seasonality + noise, so the forecasting model has
something meaningful to learn from.

Run: python seed_data.py
"""

import random
from datetime import date, timedelta

import numpy as np

from app import create_app
from models import db, Product, Warehouse, StockLevel, SalesRecord

random.seed(42)
np.random.seed(42)

PRODUCTS = [
    ("SKU-1001", "Wireless Mouse", "Electronics", 8.50),
    ("SKU-1002", "USB-C Cable 1m", "Electronics", 3.20),
    ("SKU-1003", "Cotton T-Shirt", "Apparel", 6.00),
    ("SKU-1004", "Running Shoes", "Apparel", 22.00),
    ("SKU-1005", "Notebook A5", "Stationery", 1.50),
    ("SKU-1006", "Ballpoint Pen Pack", "Stationery", 2.10),
    ("SKU-1007", "Stainless Water Bottle", "Home", 5.75),
    ("SKU-1008", "LED Desk Lamp", "Home", 14.00),
]

WAREHOUSES = [
    ("North Distribution Center", "North"),
    ("South Fulfillment Hub", "South"),
]


def generate_sales_series(days=120, base_demand=15, trend=0.03, weekly_amp=4, noise_std=2.5):
    series = []
    for d in range(days):
        weekday = d % 7
        weekly_effect = weekly_amp * np.sin(2 * np.pi * weekday / 7)
        trend_effect = trend * d
        noise = np.random.normal(0, noise_std)
        units = max(0, round(base_demand + trend_effect + weekly_effect + noise))
        series.append(units)
    return series


def seed():
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()

        products = []
        for sku, name, category, cost in PRODUCTS:
            p = Product(sku=sku, name=name, category=category, unit_cost=cost)
            db.session.add(p)
            products.append(p)

        warehouses = []
        for name, region in WAREHOUSES:
            w = Warehouse(name=name, region=region)
            db.session.add(w)
            warehouses.append(w)

        db.session.commit()

        start_date = date.today() - timedelta(days=120)

        for product in products:
            base_demand = random.randint(8, 25)
            for warehouse in warehouses:
                series = generate_sales_series(
                    days=120,
                    base_demand=base_demand * random.uniform(0.7, 1.3),
                    trend=random.uniform(-0.05, 0.08),
                )
                for i, units in enumerate(series):
                    record = SalesRecord(
                        product_id=product.id,
                        warehouse_id=warehouse.id,
                        sale_date=start_date + timedelta(days=i),
                        units_sold=units,
                    )
                    db.session.add(record)

                avg_recent_demand = int(np.mean(series[-14:]))
                stock = StockLevel(
                    product_id=product.id,
                    warehouse_id=warehouse.id,
                    quantity_on_hand=random.randint(0, avg_recent_demand * 10),
                    safety_stock=avg_recent_demand * 5,
                )
                db.session.add(stock)

        db.session.commit()
        print(f"Seeded {len(products)} products x {len(warehouses)} warehouses "
              f"with 120 days of sales history each.")


if __name__ == "__main__":
    seed()
