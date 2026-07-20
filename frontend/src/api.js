const BASE_URL = "http://127.0.0.1:5000/api";

async function get(path) {
  const res = await fetch(`${BASE_URL}${path}`);
  if (!res.ok) {
    throw new Error(`Request to ${path} failed: ${res.status}`);
  }
  return res.json();
}

export const api = {
  getProducts: () => get("/products"),
  getWarehouses: () => get("/warehouses"),
  getStock: () => get("/stock"),
  getForecast: (productId, warehouseId) =>
    get(`/forecast/${productId}/${warehouseId}`),
  getReorderRecommendations: () => get("/reorder-recommendations"),
};
