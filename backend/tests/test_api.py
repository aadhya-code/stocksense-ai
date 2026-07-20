import os
import sys
from datetime import date, timedelta

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from models import db, Product, Warehouse, StockLevel, SalesRecord


@pytest.fixture
def client():
    app = create_app(db_uri="sqlite:///:memory:")
    app.config["TESTING"] = True

    with app.app_context():
        db.create_all()

        product = Product(sku="SKU-TEST", name="Test Widget", category="Test", unit_cost=1.0)
        warehouse = Warehouse(name="Test Warehouse", region="Test Region")
        db.session.add_all([product, warehouse])
        db.session.commit()

        stock = StockLevel(
            product_id=product.id, warehouse_id=warehouse.id,
            quantity_on_hand=10, safety_stock=20,
        )
        db.session.add(stock)

        start = date.today() - timedelta(days=30)
        for i in range(30):
            db.session.add(SalesRecord(
                product_id=product.id, warehouse_id=warehouse.id,
                sale_date=start + timedelta(days=i), units_sold=5 + (i % 4),
            ))
        db.session.commit()

        yield app.test_client(), product.id, warehouse.id


def test_health(client):
    c, _, _ = client
    resp = c.get("/api/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ok"


def test_list_products(client):
    c, _, _ = client
    resp = c.get("/api/products")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data) == 1
    assert data[0]["sku"] == "SKU-TEST"


def test_list_stock(client):
    c, _, _ = client
    resp = c.get("/api/stock")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data[0]["quantity_on_hand"] == 10


def test_forecast_endpoint(client):
    c, product_id, warehouse_id = client
    resp = c.get(f"/api/forecast/{product_id}/{warehouse_id}")
    assert resp.status_code == 200
    data = resp.get_json()
    assert len(data["forecast"]) == 14
    assert data["predicted_daily_demand"] >= 0


def test_forecast_missing_history_returns_404(client):
    c, _, _ = client
    resp = c.get("/api/forecast/999/999")
    assert resp.status_code == 404


def test_reorder_recommendations_flags_low_stock(client):
    c, _, _ = client
    resp = c.get("/api/reorder-recommendations")
    assert resp.status_code == 200
    data = resp.get_json()
    # quantity_on_hand=10, safety_stock=20, demand ~6-7/day -> should need reorder
    assert len(data) == 1
    assert data[0]["needs_reorder"] is True
    assert data[0]["recommended_order_quantity"] > 0
