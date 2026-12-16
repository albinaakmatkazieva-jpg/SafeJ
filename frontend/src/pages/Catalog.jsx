import { useEffect, useMemo, useState } from "react";
import { useSearchParams } from "react-router-dom";
import PropertyCard from "../components/PropertyCard.jsx";
import useProperties from "../utils/useProperties.js";
import { searchProperties } from "../services/propertyService.js";
import { BUSINESS_PROPERTY_TYPES, BUSINESS_TYPES, TEXT_FEATURES, detectFeatures, uniqueDistricts } from "../utils/format.js";

const EMPTY = { district: "", business: "", minArea: "", maxArea: "", minPrice: "", maxPrice: "", features: [], verified: false };
const PAGE = 12;
const SIDEBAR_FEATURES = ["ventilation", "parking", "separate_entrance", "bathroom", "first_line"];

function fromParams(params) {
  return {
    ...EMPTY,
    district: params.get("district") || "",
    business: params.get("business") || "",
    minArea: params.get("minArea") || "",
    maxPrice: params.get("maxPrice") || "",
  };
}

export default function Catalog() {
  const [params, setParams] = useSearchParams();
  const { data: all } = useProperties();
  const districts = uniqueDistricts(all);

  const [form, setForm] = useState(() => fromParams(params));
  const [applied, setApplied] = useState(() => fromParams(params));
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [shown, setShown] = useState(PAGE);

  // District, max price and min area go to the search API; the rest is filtered here
  useEffect(() => {
    setLoading(true);
    setError("");
    searchProperties({ district: applied.district, maxPrice: applied.maxPrice, minArea: applied.minArea })
      .then(setItems)
      .catch(() => setError("Не удалось загрузить объявления. Проверьте, что бэкенд запущен."))
      .finally(() => setLoading(false));
  }, [applied.district, applied.maxPrice, applied.minArea]);

  const visible = useMemo(() => {
    const types = BUSINESS_PROPERTY_TYPES[applied.business];
    return items
      .filter((p) => !types || types.includes(p.propertyType))
      .filter((p) => !applied.minPrice || Number(p.price) >= Number(applied.minPrice))
      .filter((p) => !applied.maxArea || Number(p.area) <= Number(applied.maxArea))
      .filter((p) => !applied.verified || p.verified)
      .filter((p) => {
        if (!applied.features.length) return true;
        const found = detectFeatures(p);
        return applied.features.every((f) => found.includes(f));
      })
      .sort((a, b) => Number(b.verified) - Number(a.verified) || (b.id || 0) - (a.id || 0));
  }, [items, applied]);

  const apply = (next = form) => {
    setApplied(next);
    setShown(PAGE);
    const p = new URLSearchParams();
    ["district", "business", "minArea", "maxPrice"].forEach((k) => next[k] && p.set(k, next[k]));
    setParams(p, { replace: true });
  };

  const reset = () => {
    setForm(EMPTY);
    apply(EMPTY);
  };

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });
  const toggle = (f) =>
    setForm({ ...form, features: form.features.includes(f) ? form.features.filter((x) => x !== f) : [...form.features, f] });

  return (
    <div className="container page">
      <h1 className="page-title">Найдите свою локацию</h1>
      <p className="section-sub">Бишкек · каталог коммерческих помещений</p>

      <form className="top-filters" onSubmit={(e) => { e.preventDefault(); apply(); }}>
        <label className="field">
          <span>Район</span>
          <select value={form.district} onChange={set("district")}>
            <option value="">Все районы</option>
            {districts.map((d) => <option key={d} value={d}>{d}</option>)}
          </select>
        </label>
        <label className="field">
          <span>Тип бизнеса</span>
          <select value={form.business} onChange={set("business")}>
            <option value="">Любой тип</option>
            {Object.entries(BUSINESS_TYPES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
          </select>
        </label>
        <label className="field">
          <span>Площадь</span>
          <select value={form.minArea} onChange={set("minArea")}>
            <option value="">Любая</option>
            {[30, 50, 100, 200].map((a) => <option key={a} value={a}>От {a} м²</option>)}
          </select>
        </label>
        <button className="btn btn-lime" type="submit">Обновить</button>
      </form>

      <div className="catalog-layout">
        <aside className="sidebar">
          <h3>Фильтры</h3>
          <div className="field">
            <span>Цена в месяц, сом</span>
            <div className="range">
              <input type="number" min="0" placeholder="от" value={form.minPrice} onChange={set("minPrice")} />
              <input type="number" min="0" placeholder="до" value={form.maxPrice} onChange={set("maxPrice")} />
            </div>
          </div>
          <div className="field">
            <span>Площадь, м²</span>
            <div className="range">
              <input type="number" min="0" placeholder="от" value={form.minArea} onChange={set("minArea")} />
              <input type="number" min="0" placeholder="до" value={form.maxArea} onChange={set("maxArea")} />
            </div>
          </div>
          <hr />
          {SIDEBAR_FEATURES.map((f) => (
            <label key={f} className="checkbox">
              <input type="checkbox" checked={form.features.includes(f)} onChange={() => toggle(f)} />
              {TEXT_FEATURES[f].label}
            </label>
          ))}
          <label className="checkbox">
            <input type="checkbox" checked={form.verified} onChange={(e) => setForm({ ...form, verified: e.target.checked })} />
            Проверенный владелец
          </label>
          <button type="button" className="btn btn-lime" onClick={() => apply()}>Применить</button>
          <button type="button" className="link-btn" onClick={reset}>Сбросить фильтры</button>
          <p className="note">Удобства определяются по тексту объявления.</p>
        </aside>

        <section>
          <div className="results-head">
            <h2>Подходящие помещения</h2>
            <span className="muted">{loading ? "Загрузка…" : `Найдено: ${visible.length.toLocaleString("ru-RU")}`}</span>
          </div>

          {error && <div className="alert">{error}</div>}

          {loading ? (
            <div className="grid-2">{Array.from({ length: 4 }).map((_, i) => <div key={i} className="pcard skeleton" />)}</div>
          ) : !error && !visible.length ? (
            <div className="empty">
              <p>Ничего не найдено. Попробуйте смягчить фильтры.</p>
              <button className="btn btn-white btn-outline" onClick={reset}>Сбросить фильтры</button>
            </div>
          ) : (
            <>
              <div className="grid-2">{visible.slice(0, shown).map((p) => <PropertyCard key={p.id} property={p} />)}</div>
              {shown < visible.length && (
                <div className="more">
                  <button className="btn btn-white btn-outline" onClick={() => setShown((s) => s + PAGE)}>
                    Показать ещё ({visible.length - shown})
                  </button>
                </div>
              )}
            </>
          )}
        </section>
      </div>
    </div>
  );
}
