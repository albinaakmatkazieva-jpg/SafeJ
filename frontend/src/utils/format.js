export const PROPERTY_TYPES = {
  cafe: "Кафе, общепит",
  shop: "Магазин, торговля",
  salon: "Салон, услуги",
  office: "Офис",
  warehouse: "Склад, производство",
  medical: "Медицина",
  other: "Свободное назначение",
};

export const BUSINESS_TYPES = {
  cafe: "Кафе, кофейня",
  restaurant: "Ресторан",
  pharmacy: "Аптека",
  barber: "Салон, барбершоп",
  grocery: "Продуктовый магазин",
  clinic: "Клиника, кабинет",
  office: "Офис",
  shop: "Магазин",
  warehouse: "Склад",
};

export const FEATURES = {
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

export function propertyTypeLabel(type) {
  return PROPERTY_TYPES[type] || type || "Помещение";
}

export function formatPrice(value) {
  const n = Number(value);
  if (!Number.isFinite(n) || n <= 0) return "Цена договорная";
  return `${Math.round(n).toLocaleString("ru-RU")} сом/мес`;
}

export function formatArea(value) {
  const n = Number(value);
  return Number.isFinite(n) && n > 0 ? `${Math.round(n)} м²` : "";
}

export function pricePerM2(price, area) {
  const p = Number(price);
  const a = Number(area);
  if (!(p > 0 && a > 0)) return "";
  return `${Math.round(p / a).toLocaleString("ru-RU")} сом/м²`;
}

// imageUrl may hold several URLs separated by spaces
export function imageList(imageUrl) {
  return String(imageUrl || "").split(/\s+/).filter((u) => /^https?:\/\//.test(u));
}

export function safeExternalUrl(url) {
  return /^https?:\/\//.test(String(url || "")) ? url : null;
}
