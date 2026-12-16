import { PROPERTY_TYPES } from "../utils/format.js";

export default function FilterPanel({ filters, districts, onChange, onSubmit, onReset, loading }) {
  const set = (key) => (e) => onChange({ ...filters, [key]: e.target.value });

  return (
    <form
      className="filter-panel"
      onSubmit={(e) => {
        e.preventDefault();
        onSubmit();
      }}
    >
      <label>
        <span>Район</span>
        <select value={filters.district} onChange={set("district")}>
          <option value="">Все районы</option>
          {districts.map((d) => (
            <option key={d} value={d}>{d}</option>
          ))}
        </select>
      </label>
      <label>
        <span>Цена до, сом/мес</span>
        <input type="number" min="0" step="1000" placeholder="80 000" value={filters.maxPrice} onChange={set("maxPrice")} />
      </label>
      <label>
        <span>Площадь от, м²</span>
        <input type="number" min="0" placeholder="50" value={filters.minArea} onChange={set("minArea")} />
      </label>
      <label>
        <span>Тип помещения</span>
        <select value={filters.propertyType} onChange={set("propertyType")}>
          <option value="">Любой</option>
          {Object.entries(PROPERTY_TYPES).map(([k, v]) => (
            <option key={k} value={k}>{v}</option>
          ))}
        </select>
      </label>
      <div className="filter-actions">
        <button type="submit" className="btn btn-primary" disabled={loading}>
          {loading ? "Ищем…" : "Найти"}
        </button>
        <button type="button" className="btn btn-ghost" onClick={onReset} disabled={loading}>
          Сбросить
        </button>
      </div>
    </form>
  );
}
