import { useEffect, useState } from "react";
import MatchResultCard from "../components/MatchResultCard.jsx";
import { getAllProperties, matchProperties } from "../services/propertyService.js";
import { BUSINESS_TYPES, FEATURES } from "../utils/format.js";

const INITIAL = { businessType: "cafe", budgetMax: "100000", areaMin: "40", areaMax: "120", district: "", features: [], minPowerKw: "" };

export default function Match() {
  const [form, setForm] = useState(INITIAL);
  const [districts, setDistricts] = useState([]);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getAllProperties()
      .then((data) => setDistricts([...new Set(data.map((p) => p.district).filter(Boolean))].sort((a, b) => a.localeCompare(b, "ru"))))
      .catch(() => {});
  }, []);

  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });
  const toggle = (f) =>
    setForm({ ...form, features: form.features.includes(f) ? form.features.filter((x) => x !== f) : [...form.features, f] });

  const submit = (e) => {
    e.preventDefault();
    if (Number(form.areaMin) > Number(form.areaMax)) {
      setError("Минимальная площадь больше максимальной.");
      return;
    }
    setLoading(true);
    setError("");
    matchProperties(form)
      .then((data) => setResults(data.results || []))
      .catch(() => setError("Сервис подбора недоступен. Нужны запущенные бэкенд (8080) и AI-сервис (8000)."))
      .finally(() => setLoading(false));
  };

  return (
    <div className="container match-page">
      <div className="match-intro">
        <h1>Подбор помещения под бизнес</h1>
        <p className="muted">
          Модель оценивает локацию (конкуренты, трафик, окружение), бюджет, площадь и нужные удобства,
          и объясняет каждый вариант.
        </p>
      </div>

      <div className="match-layout">
        <form className="match-form" onSubmit={submit}>
          <label>
            <span>Тип бизнеса</span>
            <select value={form.businessType} onChange={set("businessType")}>
              {Object.entries(BUSINESS_TYPES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </label>
          <label>
            <span>Бюджет до, сом/мес</span>
            <input type="number" min="1000" step="1000" required value={form.budgetMax} onChange={set("budgetMax")} />
          </label>
          <div className="row-2">
            <label>
              <span>Площадь от, м²</span>
              <input type="number" min="0" value={form.areaMin} onChange={set("areaMin")} />
            </label>
            <label>
              <span>до, м²</span>
              <input type="number" min="1" value={form.areaMax} onChange={set("areaMax")} />
            </label>
          </div>
          <label>
            <span>Район</span>
            <select value={form.district} onChange={set("district")}>
              <option value="">Любой</option>
              {districts.map((d) => <option key={d} value={d}>{d}</option>)}
            </select>
          </label>
          <fieldset>
            <legend>Обязательно нужно</legend>
            <div className="chips">
              {Object.entries(FEATURES).map(([k, v]) => (
                <button type="button" key={k} className={form.features.includes(k) ? "chip on" : "chip"} onClick={() => toggle(k)} aria-pressed={form.features.includes(k)}>
                  {v}
                </button>
              ))}
            </div>
          </fieldset>
          <label>
            <span>Мощность от, кВт (необязательно)</span>
            <input type="number" min="0" value={form.minPowerKw} onChange={set("minPowerKw")} />
          </label>
          <button type="submit" className="btn btn-accent btn-block" disabled={loading}>
            {loading ? "Подбираем…" : "Подобрать"}
          </button>
        </form>

        <section className="match-results">
          {error && <div className="alert alert-error">{error}</div>}
          {results === null && !error && (
            <div className="empty">Заполните форму слева, и здесь появятся помещения, отсортированные по совпадению.</div>
          )}
          {results && results.length === 0 && (
            <div className="empty">Подходящих помещений нет. Увеличьте бюджет, расширьте площадь или уберите часть требований.</div>
          )}
          {results?.map((r, i) => <MatchResultCard key={r.listing_id ?? i} result={r} rank={i + 1} />)}
        </section>
      </div>
    </div>
  );
}
