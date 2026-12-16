// All requests go to /api on the same origin; Vite proxies them to the backend (see vite.config.js).
const API = import.meta.env.VITE_API_URL || "";

async function request(path, options) {
  const res = await fetch(`${API}${path}`, options);
  if (!res.ok) {
    const error = new Error(res.status === 404 ? "not_found" : `HTTP ${res.status}`);
    error.status = res.status;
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

export function matchProperties(form) {
  // The backend DTO uses primitive doubles for area_min/area_max: always send both.
  const body = {
    business_type: form.businessType,
    budget_max: Number(form.budgetMax),
    area_min: Number(form.areaMin) || 0,
    area_max: Number(form.areaMax) || 100000,
    districts: form.district ? [form.district] : [],
    required_features: form.features,
    min_power_kw: form.minPowerKw ? Number(form.minPowerKw) : null,
    limit: 12,
  };
  return request("/api/ai/match", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
}
