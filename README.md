# StockSense — Demand Forecasting & Smart Reorder Dashboard

A full-stack retail inventory system that predicts future demand per product
per warehouse and automatically flags when stock needs to be reordered —
instead of just tracking current stock levels like a typical CRUD inventory app.

## Why this project

Most student inventory projects are plain CRUD (add/edit/delete stock).
StockSense adds a real forecasting layer: a linear-trend + moving-average
blended model trained on historical sales data, used to predict demand and
drive automatic reorder recommendations — the same core problem real retail
supply-chain software solves.

## Architecture

```
stocksense/
├── backend/          Flask REST API + SQLite + forecasting logic
│   ├── app.py         API routes
│   ├── models.py      SQLAlchemy models (Product, Warehouse, Stock, Sales)
│   ├── forecast.py     Forecasting + reorder recommendation logic
│   ├── seed_data.py    Generates synthetic sales history to seed the DB
│   └── tests/          Pytest unit tests for API + forecasting logic
├── frontend/          React + Vite dashboard (Recharts for visualization)
└── .github/workflows/ci.yml   Runs backend tests on every push
```

## Tech stack

- **Backend:** Flask, Flask-SQLAlchemy, SQLite
- **Forecasting:** pandas, NumPy, scikit-learn (linear regression + moving average blend)
- **Frontend:** React, Vite, Recharts
- **Testing/CI:** pytest, GitHub Actions

## How the forecast works

For each product/warehouse pair, `forecast.py`:
1. Fits a linear regression on daily units sold to capture trend.
2. Blends the trend prediction with a 7-day moving average for stability.
3. Projects demand 14 days forward.
4. Feeds the predicted daily demand into a reorder rule: if projected stock
   at the end of the supplier lead time would fall below the safety stock
   threshold, it flags a reorder with a recommended order quantity.

## Running locally

### Backend
```bash
cd backend
pip install -r requirements.txt
python seed_data.py     # generates synthetic products, warehouses, 120 days of sales
python app.py            # runs on http://localhost:5000
```

### Frontend
```bash
cd frontend
npm install
npm run dev               # runs on http://localhost:5173, proxies /api to the backend
```

### Tests
```bash
cd backend
pytest -v
```

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/products` | List all products |
| GET | `/api/warehouses` | List all warehouses |
| GET | `/api/stock` | Current stock levels across all product/warehouse pairs |
| GET | `/api/forecast/<product_id>/<warehouse_id>` | 14-day demand forecast for one product/warehouse |
| GET | `/api/reorder-recommendations` | All product/warehouse pairs currently flagged for reorder |

## Data

Sales history is synthetically generated (`seed_data.py`) with trend + weekly
seasonality + random noise, so the forecasting model has realistic patterns
to learn from without needing a licensed dataset.

## Possible extensions

- Swap the linear-trend model for a proper time-series model (e.g. Prophet or ARIMA)
- Add supplier lead-time variability per product
- Add authentication and multi-user roles (warehouse manager vs. admin)
- Deploy backend + frontend (Render/Railway + Vercel) for a live demo link

## Deployment

Deployment is planned for a future update. The project can currently be run locally by following the setup instructions above.