import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import FilterPanel from "../components/FilterPanel.jsx";
import PropertyCard from "../components/PropertyCard.jsx";
import SearchBar from "../components/SearchBar.jsx";
import { getAllProperties, searchProperties } from "../services/propertyService.js";

const EMPTY = { district: "", maxPrice: "", minArea: "", propertyType: "" };
const PAGE = 24;

const SORTS = {
  new: { label: "Сначала новые", fn: (a, b) => (b.id || 0) - (a.id || 0) },
  cheap: { label: "Сначала дешёвые", fn: (a, b) => (Number(a.price) || Infinity) - (Number(b.price) || Infinity) },
  expensive: { label: "Сначала дорогие", fn: (a, b) => (Number(b.price) || 0) - (Number(a.price) || 0) },
  area: { label: "По площади", fn: (a, b) => (Number(b.area) || 0) - (Number(a.area) || 0) },
};

export default function Home() {
  const [all, setAll] = useState([]);
  const [items, setItems] = useState([]);
  const [filters, setFilters] = useState(EMPTY);
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState("new");
  const [shown, setShown] = useState(PAGE);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getAllProperties()
      .then((data) => {
        setAll(data);
        setItems(data);
      })
      .catch(() => setError("Не удалось загрузить объявления. Проверьте, что бэкенд запущен на localhost:8080."))
      .finally(() => setLoading(false));
  }, []);

  const districts = useMemo(
    () => [...new Set(all.map((p) => p.district).filter(Boolean))].sort((a, b) => a.localeCompare(b, "ru")),
    [all]
  );

  const runSearch = (f = filters) => {
    setLoading(true);
    setError("");
    setShown(PAGE);
    searchProperties(f)
      .then(setItems)
      .catch(() => setError("Поиск не сработал. Попробуйте ещё раз."))
      .finally(() => setLoading(false));
  };

  const reset = () => {
    setFilters(EMPTY);
    setQuery("");
    runSearch(EMPTY);
  };

  // Property type and free-text search are applied on the client: the search API has no such parameters
  const visible = useMemo(() => {
    const q = query.trim().toLowerCase();
    return items
      .filter((p) => !filters.propertyType || p.propertyType === filters.propertyType)
      .filter((p) => !q || [p.title, p.address, p.description, p.district].some((s) => String(s || "").toLowerCase().includes(q)))
      .sort(SORTS[sort].fn);
  }, [items, filters.propertyType, query, sort]);

  return (
    <>
      <section className="hero">
        <div className="container hero-inner">
          <div>
            <h1>Помещение для бизнеса в Бишкеке за минуты</h1>
            <p>
              Каталог коммерческой недвижимости с данными о локации. Расскажите, какой у вас бизнес,
              и SafeJ подберёт подходящие помещения и объяснит, почему они подходят.
            </p>
            <div className="hero-actions">
              <Link to="/match" className="btn btn-accent">Подобрать под мой бизнес</Link>
              <a href="#catalog" className="btn btn-light">Смотреть каталог</a>
            </div>
          </div>
          <ul className="hero-stats">
            <li><strong>{all.length ? all.length.toLocaleString("ru-RU") : "—"}</strong><span>объявлений</span></li>
            <li><strong>{districts.length || "—"}</strong><span>районов</span></li>
            <li><strong>AI</strong><span>оценка локации</span></li>
          </ul>
        </div>
      </section>

      <section id="catalog" className="container catalog">
        <div className="catalog-head">
          <h2>Каталог помещений</h2>
          <SearchBar value={query} onChange={(v) => { setQuery(v); setShown(PAGE); }} />
        </div>

        <FilterPanel
          filters={filters}
          districts={districts}
          onChange={setFilters}
          onSubmit={() => runSearch()}
          onReset={reset}
          loading={loading}
        />

        <div className="catalog-toolbar">
          <span className="muted">{loading ? "Загрузка…" : `Найдено: ${visible.length.toLocaleString("ru-RU")}`}</span>
          <select value={sort} onChange={(e) => setSort(e.target.value)} aria-label="Сортировка">
            {Object.entries(SORTS).map(([k, s]) => <option key={k} value={k}>{s.label}</option>)}
          </select>
        </div>

        {error && <div className="alert alert-error">{error}</div>}

        {loading && !items.length ? (
          <div className="grid">
            {Array.from({ length: 8 }).map((_, i) => <div key={i} className="card skeleton" />)}
          </div>
        ) : !error && visible.length === 0 ? (
          <div className="empty">
            <p>Ничего не найдено. Попробуйте смягчить фильтры.</p>
            <button className="btn btn-ghost" onClick={reset}>Сбросить фильтры</button>
          </div>
        ) : (
          <>
            <div className="grid">
              {visible.slice(0, shown).map((p) => <PropertyCard key={p.id} property={p} />)}
            </div>
            {shown < visible.length && (
              <div className="more">
                <button className="btn btn-ghost" onClick={() => setShown((s) => s + PAGE)}>
                  Показать ещё ({visible.length - shown})
                </button>
              </div>
            )}
          </>
        )}
      </section>
    </>
  );
}
