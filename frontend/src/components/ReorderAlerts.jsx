export default function ReorderAlerts({ recommendations }) {
  return (
    <div className="panel">
      <h2>Reorder Recommendations</h2>
      {recommendations.length === 0 ? (
        <p className="hint">No reorders needed right now — all stock levels are healthy.</p>
      ) : (
        <ul className="alert-list">
          {recommendations.map((rec) => (
            <li key={`${rec.product_id}-${rec.warehouse_id}`} className="alert-item">
              <div className="alert-title">
                {rec.product_name} <span className="sku">({rec.sku})</span>
              </div>
              <div className="alert-meta">{rec.warehouse_name}</div>
              <div className="alert-detail">
                On hand: {rec.quantity_on_hand} · Predicted demand:{" "}
                {rec.predicted_daily_demand}/day · Projected at lead time:{" "}
                {rec.projected_stock_at_lead_time}
              </div>
              <div className="alert-action">
                Recommended order: <strong>{rec.recommended_order_quantity} units</strong>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
