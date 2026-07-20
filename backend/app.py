import os

import pandas as pd
from flask import Flask, jsonify
from flask_cors import CORS

from models import db, Product, Warehouse, StockLevel, SalesRecord
from forecast import build_forecast, reorder_recommendation


def create_app(db_uri: str = None):
    app = Flask(__name__)
    CORS(app)

    base_dir = os.path.abspath(os.path.dirname(__file__))
    app.config["SQLALCHEMY_DATABASE_URI"] = db_uri or f"sqlite:///{base_dir}/stocksense.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    register_routes(app)
    return app


def register_routes(app: Flask):

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok"})

    @app.get("/api/products")
    def list_products():
        products = Product.query.all()
        return jsonify([p.to_dict() for p in products])

    @app.get("/api/warehouses")
    def list_warehouses():
        warehouses = Warehouse.query.all()
        return jsonify([w.to_dict() for w in warehouses])

    @app.get("/api/stock")
    def list_stock():
        stock = StockLevel.query.all()
        return jsonify([s.to_dict() for s in stock])

    @app.get("/api/forecast/<int:product_id>/<int:warehouse_id>")
    def forecast(product_id, warehouse_id):
        records = (
            SalesRecord.query.filter_by(product_id=product_id, warehouse_id=warehouse_id)
            .order_by(SalesRecord.sale_date)
            .all()
        )
        if not records:
            return jsonify({"error": "No sales history for this product/warehouse"}), 404

        df = pd.DataFrame(
            [{"sale_date": r.sale_date, "units_sold": r.units_sold} for r in records]
        )
        result = build_forecast(df, horizon_days=14)
        return jsonify(result)

    @app.get("/api/reorder-recommendations")
    def reorder_recommendations():
        results = []
        stock_levels = StockLevel.query.all()

        for stock in stock_levels:
            records = (
                SalesRecord.query.filter_by(
                    product_id=stock.product_id, warehouse_id=stock.warehouse_id
                )
                .order_by(SalesRecord.sale_date)
                .all()
            )
            if not records:
                continue

            df = pd.DataFrame(
                [{"sale_date": r.sale_date, "units_sold": r.units_sold} for r in records]
            )
            forecast_result = build_forecast(df, horizon_days=14)
            rec = reorder_recommendation(
                predicted_daily_demand=forecast_result["predicted_daily_demand"],
                quantity_on_hand=stock.quantity_on_hand,
                safety_stock=stock.safety_stock,
            )

            if rec["needs_reorder"]:
                results.append({
                    "product_id": stock.product_id,
                    "product_name": stock.product.name,
                    "sku": stock.product.sku,
                    "warehouse_id": stock.warehouse_id,
                    "warehouse_name": stock.warehouse.name,
                    "quantity_on_hand": stock.quantity_on_hand,
                    "predicted_daily_demand": forecast_result["predicted_daily_demand"],
                    **rec,
                })

        results.sort(key=lambda r: r["projected_stock_at_lead_time"])
        return jsonify(results)


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=5000)
