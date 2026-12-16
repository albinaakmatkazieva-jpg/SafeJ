// All requests go to /api on the same origin; Vite proxies them to the backend (see vite.config.js).
const API = import.meta.env.VITE_API_URL || "";

async function request(path, options) {
  const res = await fetch(`${API}${path}`, options);
  if (!res.ok) {
    const error = new Error(`HTTP ${res.status}`);
    error.status = res.status;
    try {
      error.body = await res.json();
    } catch {
      error.body = null;
    }
    throw error;
  }
  return res.json();
}

export function getAllProperties() {
  return request("/api/properties");
}

export function getPropertyById(id) {
  return request(`/api/properties/${encodeURIComponent(id)}`);
}

export function searchProperties({ district, maxPrice, minArea }) {
  const params = new URLSearchParams();
  if (district) params.set("district", district);
  if (maxPrice) params.set("maxPrice", maxPrice);
  if (minArea) params.set("minArea", minArea);
  const query = params.toString();
  return request(`/api/properties${query ? `/search?${query}` : ""}`);
}

export function createProperty(property) {
  return request("/api/properties", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(property),
  });
}

// The backend DTO uses primitive doubles for budget/area: always send numbers.
export function matchProperties(req) {
  return request("/api/ai/match", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      business_type: req.businessType,
      budget_max: req.budgetMax,
      area_min: req.areaMin,
      area_max: req.areaMax,
      districts: req.districts || [],
      required_features: req.features || [],
      min_power_kw: req.minPowerKw ?? null,
      limit: req.limit ?? 6,
    }),
  });
}
