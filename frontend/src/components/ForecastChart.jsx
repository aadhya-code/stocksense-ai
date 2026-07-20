import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

export default function ForecastChart({ selectedLabel, forecastData }) {
  if (!forecastData) {
    return (
      <div className="panel">
        <h2>Demand Forecast</h2>
        <p className="hint">Select a product/warehouse row to see its forecast.</p>
      </div>
    );
  }

  const { history, forecast, predicted_daily_demand } = forecastData;

  const historyPoints = history.slice(-21).map((h) => ({
    date: h.date,
    actual: h.units_sold,
  }));
  const forecastPoints = forecast.map((f) => ({
    date: f.date,
    predicted: f.predicted_units,
  }));

  const combined = [...historyPoints, ...forecastPoints];

  return (
    <div className="panel">
      <h2>Demand Forecast{selectedLabel ? ` — ${selectedLabel}` : ""}</h2>
      <p className="hint">
        Predicted average daily demand (next 14 days): <strong>{predicted_daily_demand}</strong> units
      </p>
      <ResponsiveContainer width="100%" height={280}>
        <LineChart data={combined}>
          <CartesianGrid strokeDasharray="3 3" stroke="#2a2f3a" />
          <XAxis dataKey="date" tick={{ fontSize: 11 }} minTickGap={20} />
          <YAxis tick={{ fontSize: 11 }} />
          <Tooltip />
          <Legend />
          <Line type="monotone" dataKey="actual" stroke="#3b82f6" dot={false} strokeWidth={2} name="Actual sales" />
          <Line type="monotone" dataKey="predicted" stroke="#f59e0b" dot={false} strokeWidth={2} strokeDasharray="5 4" name="Forecast" />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
