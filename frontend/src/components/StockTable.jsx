export default function StockTable({ stock, selected, onSelect }) {
  return (
    <div className="panel">
      <h2>Stock Levels</h2>
      <table className="stock-table">
        <thead>
          <tr>
            <th>SKU</th>
            <th>Product</th>
            <th>Warehouse</th>
            <th>On Hand</th>
            <th>Safety Stock</th>
          </tr>
        </thead>
        <tbody>
          {stock.map((row) => {
            const isSelected =
              selected &&
              selected.product_id === row.product_id &&
              selected.warehouse_id === row.warehouse_id;
            const low = row.quantity_on_hand < row.safety_stock;
            return (
              <tr
                key={row.id}
                onClick={() =>
                  onSelect({
                    product_id: row.product_id,
                    warehouse_id: row.warehouse_id,
                    product_name: row.product_name,
                  })
                }
                className={
                  (isSelected ? "row-selected " : "") + (low ? "row-low" : "")
                }
              >
                <td>{row.sku}</td>
                <td>{row.product_name}</td>
                <td>{row.warehouse_name}</td>
                <td>{row.quantity_on_hand}</td>
                <td>{row.safety_stock}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
