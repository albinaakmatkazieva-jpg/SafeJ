export const PROPERTY_TYPES = {
  cafe: "Кафе, общепит",
  shop: "Торговое помещение",
  salon: "Салон, услуги",
  office: "Офис",
  warehouse: "Склад, производство",
  medical: "Медицина",
  other: "Свободное назначение",
};

export const BUSINESS_TYPES = {
  cafe: "Кофейня, кафе",
  restaurant: "Ресторан",
  pharmacy: "Аптека",
  barber: "Салон, барбершоп",
  grocery: "Продуктовый магазин",
  clinic: "Клиника, кабинет",
  office: "Офис",
  shop: "Магазин",
  warehouse: "Склад",
};

// Which property types suit each business (same idea as the AI matcher)
export const BUSINESS_PROPERTY_TYPES = {
  cafe: ["cafe", "other", "shop"],
  restaurant: ["cafe", "other"],
  pharmacy: ["medical", "shop", "other"],
  barber: ["salon", "other", "shop"],
  grocery: ["shop", "other"],
  clinic: ["medical", "office", "other"],
  office: ["office", "other"],
  shop: ["shop", "other"],
  warehouse: ["warehouse", "other"],
};

// Features the AI service understands
export const AI_FEATURES = {
  separate_entrance: "Отдельный вход",
  first_line: "Первая линия",
  ventilation: "Вытяжка",
  water_sewage: "Вода и канализация",
  bathroom: "Санузел",
  gas: "Газ",
  three_phase: "3 фазы",
  parking: "Парковка",
  air_conditioning: "Кондиционер",
  renovated: "Ремонт",
  first_floor: "Первый этаж",
};

// Features detected in listing text (the backend has no separate columns for them)
export const TEXT_FEATURES = {
  ventilation: { label: "Вытяжка", re: /вытяжк|вентиляц/i },
  parking: { label: "Парковка", re: /парковк/i },
  separate_entrance: { label: "Отдельный вход", re: /отдельн\S*\s+вход/i },
  bathroom: { label: "Санузел", re: /сан\.?\s?узел|туалет/i },
  first_line: { label: "Первая линия", re: /перв\S*\s+лини/i },
  renovated: { label: "Ремонт", re: /евроремонт|с ремонтом|свежий ремонт|хороший ремонт/i },
};

export function detectFeatures(p) {
  const text = `${p.title || ""} ${p.description || ""}`;
  return Object.entries(TEXT_FEATURES).filter(([, f]) => f.re.test(text)).map(([k]) => k);
}

export function detectPowerKw(p) {
  const m = `${p.title || ""} ${p.description || ""}`.match(/(\d{1,4}(?:[.,]\d)?)\s*квт/i);
  return m ? Number(m[1].replace(",", ".")) : null;
}

export function propertyTypeLabel(type) {
  return PROPERTY_TYPES[type] || type || "Помещение";
}

export function formatNumber(n) {
  return Math.round(Number(n)).toLocaleString("ru-RU");
}

export function formatPrice(value) {
  const n = Number(value);
  if (!Number.isFinite(n) || n <= 0) return "Цена договорная";
  return `${formatNumber(n)} сом / мес.`;
}

export function formatArea(value) {
  const n = Number(value);
  return Number.isFinite(n) && n > 0 ? `${Math.round(n)} м²` : "";
}

export function pricePerM2(price, area) {
  const p = Number(price);
  const a = Number(area);
  return p > 0 && a > 0 ? `${formatNumber(p / a)} сом/м²` : "";
}

// imageUrl may hold several URLs separated by spaces
export function imageList(imageUrl) {
  return String(imageUrl || "").split(/\s+/).filter((u) => /^https?:\/\//.test(u));
}

export function safeExternalUrl(url) {
  return /^https?:\/\//.test(String(url || "")) ? url : null;
}

// Hide placeholder district values such as "Не указан"
export function districtName(d) {
  return d && !/^не\s*указан/i.test(String(d).trim()) ? d : "";
}

export function uniqueDistricts(list) {
  return [...new Set(list.map((p) => districtName(p.district)).filter(Boolean))].sort((a, b) => a.localeCompare(b, "ru"));
}
