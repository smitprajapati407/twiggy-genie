// Every call to the Django backend lives in this file.

export const API_BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

// Turns Django's error replies into one readable sentence.
function readError(data) {
  if (!data) return "Something went wrong";
  if (data.message || data.error || data.detail) return data.message || data.error || data.detail;
  return Object.entries(data)
    .map(([field, problems]) => `${field}: ${[].concat(problems).join(" ")}`)
    .join(" | ");
}

async function request(path, { token, method = "GET", body } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body) headers["Content-Type"] = "application/json";

  const response = await fetch(`${API_BASE}${path}`, { method, headers, body: body && JSON.stringify(body) });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const error = new Error(readError(data));
    error.status = response.status;
    throw error;
  }
  return data;
}

export const login = (username, password) =>
  request("/api/auth/login", { method: "POST", body: { username, password } });
export const signup = (details) => request("/api/auth/signup", { method: "POST", body: details });
export const createDemoToken = (profile) =>
  request("/api/eval/token", { method: "POST", body: profile });
export const getProfile = (token) => request("/api/me", { token });
export const saveProfile = (token, changes) =>
  request("/api/me", { token, method: "PATCH", body: changes });
export const getCart = (token) => request("/api/cart", { token });
export const clearCart = (token) => request("/api/cart", { token, method: "DELETE" });
export const getRestaurants = (params = {}) => {
  const qs = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== "" && v !== null && v !== undefined && v !== false) {
      qs.set(k, String(v));
    }
  });
  const query = qs.toString();
  return request(`/api/restaurants${query ? `?${query}` : ""}`);
};

export const getRestaurantMenu = (restaurantId) =>
  request(`/api/restaurants/${restaurantId}/menu`);

export const addCartItem = (token, dishId, quantity = 1) =>
  request("/api/cart/items", {
    token,
    method: "POST",
    body: { dish_id: dishId, quantity },
  });
export const getOrders = (token) => request("/api/orders", { token });
export const cancelOrder = (token, id) =>
  request(`/api/orders/${id}/cancel`, { token, method: "POST" });
export const resetChat = (token) =>
  request("/api/chat", { token, method: "POST", body: { reset: true } });

// Sends one message and calls onEvent(event) each time Django streams something.
export async function streamChat(token, message, onEvent) {
  const response = await fetch(`${API_BASE}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` },
    body: JSON.stringify({ message }),
  });
  if (!response.ok) throw new Error(`Server error ${response.status}`);

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { value, done } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    // Events are separated by a blank line. The last piece may be incomplete, so keep it.
    const parts = buffer.split("\n\n");
    buffer = parts.pop();

    for (const part of parts) {
      if (part.startsWith("data: ")) onEvent(JSON.parse(part.slice(6)));
    }
  }
}
