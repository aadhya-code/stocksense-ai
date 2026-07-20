"""
Demand forecasting for a single product/warehouse pair.

Approach: fit a simple linear-trend regression on daily units sold
(captures upward/downward trend) and blend it with a 7-day moving
average (captures recent momentum) to produce a forecast for the
next N days. This is intentionally lightweight -- no external APIs,
no heavy models -- but it is a real, testable statistical forecast
rather than a hardcoded guess.
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


def build_forecast(sales_df: pd.DataFrame, horizon_days: int = 14) -> dict:
    """
    sales_df: DataFrame with columns ['sale_date', 'units_sold'], one row per day.
    horizon_days: how many days ahead to forecast.

    Returns a dict with historical series, forecast series, and a
    single predicted average daily demand used for reorder logic.
    """
    if sales_df.empty:
        return {
            "history": [],
            "forecast": [],
            "predicted_daily_demand": 0.0,
        }

    df = sales_df.sort_values("sale_date").reset_index(drop=True)
    df["day_index"] = np.arange(len(df))

    X = df[["day_index"]].values
    y = df["units_sold"].values

    model = LinearRegression()
    model.fit(X, y)

    # Blend trend prediction with recent 7-day moving average for stability
    recent_avg = df["units_sold"].tail(7).mean()

    future_index = np.arange(len(df), len(df) + horizon_days).reshape(-1, 1)
    trend_pred = model.predict(future_index)
    blended_pred = 0.5 * trend_pred + 0.5 * recent_avg
    blended_pred = np.clip(blended_pred, a_min=0, a_max=None)

    last_date = pd.to_datetime(df["sale_date"].iloc[-1])
    forecast_dates = [
        (last_date + pd.Timedelta(days=i + 1)).date().isoformat()
        for i in range(horizon_days)
    ]

    history = [
        {"date": pd.to_datetime(d).date().isoformat(), "units_sold": int(u)}
        for d, u in zip(df["sale_date"], df["units_sold"])
    ]
    forecast = [
        {"date": d, "predicted_units": round(float(p), 1)}
        for d, p in zip(forecast_dates, blended_pred)
    ]

    return {
        "history": history,
        "forecast": forecast,
        "predicted_daily_demand": round(float(np.mean(blended_pred)), 2),
    }


def reorder_recommendation(predicted_daily_demand: float, quantity_on_hand: int,
                            safety_stock: int, lead_time_days: int = 7) -> dict:
    """
    Decide whether a reorder is needed: if projected stock at the end
    of the supplier lead time would fall below safety stock, flag it.
    """
    projected_stock = quantity_on_hand - (predicted_daily_demand * lead_time_days)
    needs_reorder = projected_stock < safety_stock

    recommended_qty = 0
    if needs_reorder:
        # Order enough to cover lead time demand plus refill safety stock
        recommended_qty = int(np.ceil(
            (predicted_daily_demand * lead_time_days) + safety_stock - quantity_on_hand
        ))
        recommended_qty = max(recommended_qty, 0)

    return {
        "needs_reorder": bool(needs_reorder),
        "projected_stock_at_lead_time": round(float(projected_stock), 1),
        "recommended_order_quantity": recommended_qty,
    }
