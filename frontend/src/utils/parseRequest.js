// Turns a free-text request ("кофейня до 60 000, нужна вытяжка") into parameters for /api/ai/match.
import { AI_FEATURES, BUSINESS_TYPES, formatNumber } from "./format.js";

const BUSINESS_WORDS = [
  ["restaurant", /ресторан/],
  ["cafe", /кофейн|кафе|кофе|пекарн|бар\b|фастфуд|столов/],
  ["pharmacy", /аптек/],
  ["barber", /барбер|салон|парикмахер|маникюр|beauty|бьюти/],
  ["grocery", /продукт|минимаркет|супермаркет/],
  ["clinic", /клиник|стоматолог|медицин|кабинет врача|лаборатор/],
  ["warehouse", /склад|производств|цех/],
  ["office", /офис|сотрудник|коворкинг/],
  ["shop", /магазин|бутик|шоурум|торгов/],
];

const FEATURE_WORDS = [
  ["ventilation", /вытяжк|вентиляц/],
  ["parking", /парковк/],
  ["separate_entrance", /отдельн\S*\s+вход/],
  ["bathroom", /санузел|сан\.\s?узел|туалет/],
  ["first_line", /перв\S*\s+лини/],
  ["gas", /\bгаз/],
  ["three_phase", /3\s*фаз|тр[её]хфаз/],
  ["air_conditioning", /кондиц/],
  ["renovated", /ремонт/],
  ["water_sewage", /канализ|водопровод/],
  ["first_floor", /перв\S*\s+этаж/],
];

const DEFAULT_AREA = {
  cafe: [40, 150], restaurant: [80, 300], pharmacy: [20, 80], barber: [20, 80], grocery: [30, 150],
  clinic: [40, 200], office: [20, 200], shop: [20, 200], warehouse: [100, 2000],
};

function parseBudget(text) {
  const re = /(\d[\d\s]*(?:[.,]\d+)?)\s*(тыс\S*|т\.?\s?с|k|к)?(?=\s|$|[^\dа-яa-z])/gi;
  let best = null;
  for (const m of text.matchAll(re)) {
    let n = Number(m[1].replace(/\s/g, "").replace(",", "."));
    if (m[2]) n *= 1000;
    const after = text.slice(m.index + m[0].length, m.index + m[0].length + 6);
    if (/^\s*(м|кв|сотр|кв?т|чел)/.test(after)) continue; // area, staff or kW, not money
    if (n >= 5000 && (!best || n > best)) best = n;
  }
  return best;
}

function parseArea(text) {
  const m = text.match(/(\d{2,5})\s*(м²|м2|кв\.?\s?м|квадрат|метр)/);
  if (m) return Number(m[1]);
  const staff = text.match(/(\d{1,3})\s*(сотрудник|человек|рабочих мест)/);
  return staff ? Number(staff[1]) * 6 : null;
}

export function parseRequest(raw, districts = []) {
  const text = ` ${raw.toLowerCase()} `;
  const business = BUSINESS_WORDS.find(([, re]) => re.test(text))?.[0] || null;
  const budget = parseBudget(text);
  const area = parseArea(text);
  const features = FEATURE_WORDS.filter(([, re]) => re.test(text)).map(([k]) => k);
  const kw = text.match(/(\d{1,4})\s*квт/);
  const found = districts.filter((d) => text.includes(d.toLowerCase().slice(0, Math.max(5, d.length - 3))));

  const [defMin, defMax] = DEFAULT_AREA[business || "office"];
  const req = {
    businessType: business,
    budgetMax: budget || 200000,
    areaMin: area ? Math.round(area * 0.8) : defMin,
    areaMax: area ? Math.round(area * 1.3) : defMax,
    districts: found,
    features,
    minPowerKw: kw ? Number(kw[1]) : null,
    limit: 6,
  };

  const summary = [
    business ? BUSINESS_TYPES[business] : null,
    budget ? `до ${formatNumber(budget)} сом` : "бюджет не указан — беру до 200 000 сом",
    `${req.areaMin}–${req.areaMax} м²`,
    found.length ? found.join(", ") : null,
    ...features.map((f) => AI_FEATURES[f].toLowerCase()),
    req.minPowerKw ? `от ${req.minPowerKw} кВт` : null,
  ].filter(Boolean).join(" · ");

  return { req, summary, needsBusiness: !business };
}
