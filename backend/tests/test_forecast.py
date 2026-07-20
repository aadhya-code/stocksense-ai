import os
import sys
from datetime import date, timedelta

import pandas as pd

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from forecast import build_forecast, reorder_recommendation


def make_sales_df(units_list, start=None):
    start = start or (date.today() - timedelta(days=len(units_list)))
    return pd.DataFrame({
        "sale_date": [start + timedelta(days=i) for i in range(len(units_list))],
        "units_sold": units_list,
    })


def test_build_forecast_empty_returns_zero_demand():
    df = make_sales_df([])
    result = build_forecast(df)
    assert result["predicted_daily_demand"] == 0.0
    assert result["forecast"] == []


def test_build_forecast_flat_demand_predicts_close_to_average():
    df = make_sales_df([10] * 30)
    result = build_forecast(df, horizon_days=7)
    assert len(result["forecast"]) == 7
    assert 8 <= result["predicted_daily_demand"] <= 12


def test_build_forecast_upward_trend_predicts_higher_than_historical_average():
    units = list(range(1, 31))  # steadily increasing 1..30
    df = make_sales_df(units)
    result = build_forecast(df, horizon_days=7)
    historical_avg = sum(units) / len(units)
    assert result["predicted_daily_demand"] > historical_avg


def test_reorder_recommendation_flags_when_projected_stock_low():
    rec = reorder_recommendation(
        predicted_daily_demand=10, quantity_on_hand=20, safety_stock=30, lead_time_days=7
    )
    assert rec["needs_reorder"] is True
    assert rec["recommended_order_quantity"] > 0


def test_reorder_recommendation_no_flag_when_stock_healthy():
    rec = reorder_recommendation(
        predicted_daily_demand=2, quantity_on_hand=500, safety_stock=20, lead_time_days=7
    )
    assert rec["needs_reorder"] is False
    assert rec["recommended_order_quantity"] == 0
