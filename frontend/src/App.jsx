import { useEffect, useState } from "react";
import { api } from "./api";
import StockTable from "./components/StockTable";
import ForecastChart from "./components/ForecastChart";
import ReorderAlerts from "./components/ReorderAlerts";

export default function App() {
  const [stock, setStock] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [selected, setSelected] = useState(null);
  const [forecastData, setForecastData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    Promise.all([api.getStock(), api.getReorderRecommendations()])
      .then(([stockData, recData]) => {
        setStock(stockData);
        setRecommendations(recData);
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    if (!selected) return;
    api
      .getForecast(selected.product_id, selected.warehouse_id)
      .then(setForecastData)
      .catch((err) => setError(err.message));
  }, [selected]);

  if (loading) return <div className="loading">Loading StockSense...</div>;
  if (error) return <div className="loading">Error: {error}</div>;

  return (
    <div className="app">
      <header className="app-header">
        <h1>StockSense</h1>
        <p>Demand forecasting & smart reorder dashboard</p>
      </header>

      <div className="grid">
        <div className="col-left">
          <StockTable stock={stock} selected={selected} onSelect={setSelected} />
        </div>
        <div className="col-right">
          <ForecastChart
            selectedLabel={selected?.product_name}
            forecastData={forecastData}
          />
          <ReorderAlerts recommendations={recommendations} />
        </div>
      </div>
    </div>
  );
}
