import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import PropertyCard from "../components/PropertyCard.jsx";
import useProperties from "../utils/useProperties.js";
import { BUSINESS_TYPES, imageList, uniqueDistricts } from "../utils/format.js";

const ADVANTAGES = [
  ["Без риелторов", "Прямой контакт с владельцем и прозрачные условия."],
  ["Проверка владельцев", "Верификация личности и документов на объект."],
  ["Умный выбор локации", "ИИ подбирает помещения под задачи бизнеса."],
];

// Illustrative scores for the demo block (marked as such on the page)
const DEMO_DISTRICTS = [
  { name: "Ленинский", level: "mid", scores: [72, 81, 58, 64] },
  { name: "Первомайский", level: "high", scores: [86, 78, 62, 71] },
  { name: "Свердловский", level: "low", scores: [54, 63, 70, 82] },
  { name: "Октябрьский", level: "mid", scores: [68, 70, 66, 77] },
];
const SCORE_NAMES = ["Пешеходный трафик", "Транспортная доступность", "Уровень конкуренции", "Доступность аренды"];

function HeroImage({ fallback }) {
  const [ownFailed, setOwnFailed] = useState(false);
  const [fallbackFailed, setFallbackFailed] = useState(false);
  // Designer's picture from public/hero.jpg; if it is missing, a listing photo
  if (!ownFailed) return <img className="hero-photo" src="/hero.jpg" alt="" onError={() => setOwnFailed(true)} />;
  if (fallback && !fallbackFailed) return <img className="hero-photo" src={fallback} alt="" onError={() => setFallbackFailed(true)} />;
  return <div className="hero-photo hero-photo-empty" />;
}

export default function Home() {
  const navigate = useNavigate();
  const { data } = useProperties();
  const districts = uniqueDistricts(data);
  const [search, setSearch] = useState({ district: "", minArea: "", business: "" });
  const [active, setActive] = useState(1);

  const withPhoto = data.filter((p) => imageList(p.imageUrl).length);
  const featured = [...withPhoto.filter((p) => p.verified), ...withPhoto.filter((p) => !p.verified)].slice(0, 3);
  const heroFallback = withPhoto[0] ? imageList(withPhoto[0].imageUrl)[0] : null;

  const submit = (e) => {
    e.preventDefault();
    const params = new URLSearchParams(Object.entries(search).filter(([, v]) => v));
    navigate(`/catalog${params.toString() ? `?${params}` : ""}`);
  };

  const district = DEMO_DISTRICTS[active];

  return (
    <>
      <section className="hero">
        <div className="container">
          <div className="hero-grid">
            <div>
              <div className="eyebrow eyebrow-light">Коммерческая недвижимость Бишкека</div>
              <h1>Большие идеи начинаются с правильного места.</h1>
              <p>Найдите пространство для вашего бизнеса. Напрямую от проверенных владельцев, с аналитикой локаций и ИИ-помощником.</p>
              <div className="hero-actions">
                <Link to="/catalog" className="btn btn-lime">Найти помещение</Link>
                <Link to="/add" className="btn btn-white">Сдать помещение</Link>
              </div>
            </div>
            <HeroImage fallback={heroFallback} />
          </div>

          <form className="search-card" onSubmit={submit}>
            <label className="field">
              <span>Район</span>
              <select value={search.district} onChange={(e) => setSearch({ ...search, district: e.target.value })}>
                <option value="">Все районы</option>
                {districts.map((d) => <option key={d} value={d}>{d}</option>)}
              </select>
            </label>
            <label className="field">
              <span>Площадь</span>
              <select value={search.minArea} onChange={(e) => setSearch({ ...search, minArea: e.target.value })}>
                <option value="">Любая</option>
                {[30, 50, 100, 200].map((a) => <option key={a} value={a}>От {a} м²</option>)}
              </select>
            </label>
            <label className="field">
              <span>Тип бизнеса</span>
              <select value={search.business} onChange={(e) => setSearch({ ...search, business: e.target.value })}>
                <option value="">Любой тип</option>
                {Object.entries(BUSINESS_TYPES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
              </select>
            </label>
            <button className="btn btn-lime" type="submit">Найти</button>
          </form>
        </div>
      </section>

      <section className="section">
        <div className="container">
          <h2 className="section-title">Больше возможностей. Меньше рисков.</h2>
          <p className="section-sub">Открывайте бизнес с уверенностью — без лишних посредников.</p>
          <div className="grid-3">
            {ADVANTAGES.map(([title, text], i) => (
              <div key={title} className="adv-card">
                <div className="adv-num">0{i + 1}</div>
                <h3>{title}</h3>
                <p>{text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="section section-green">
        <div className="container">
          <div className="eyebrow">Аналитика локаций</div>
          <h2 className="section-title navy">Выбирайте не просто адрес, а потенциал.</h2>
          <p className="section-sub">Сравните районы Бишкека по трафику, конкуренции, доступности и стоимости аренды.</p>
          <div className="analytics">
            <div className="analytics-map">
              <div className="district-grid">
                {DEMO_DISTRICTS.map((d, i) => (
                  <button key={d.name} type="button" className={`district-tile lvl-${d.level} ${i === active ? "active" : ""}`} onClick={() => setActive(i)}>
                    <span className="district-pill">{d.name}</span>
                  </button>
                ))}
              </div>
              <div className="legend">
                <span><i className="lvl-high" />Высокий</span>
                <span><i className="lvl-mid" />Средний</span>
                <span><i className="lvl-low" />Низкий</span>
              </div>
              <p className="note">Схема и значения условные · пример интерфейса.</p>
            </div>
            <div className="analytics-panel">
              <h3>{district.name} район</h3>
              <p className="muted small">Пример оценки для кофейни</p>
              {SCORE_NAMES.map((name, i) => (
                <div key={name} className="score-row">
                  <div className="score-head"><span>{name}</span><strong>{district.scores[i]}/100</strong></div>
                  <div className="bar"><div style={{ width: `${district.scores[i]}%` }} /></div>
                </div>
              ))}
              <Link to="/assistant" className="btn btn-lime btn-block">Подобрать помещение с ИИ</Link>
            </div>
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container">
          <div className="section-head">
            <div>
              <h2 className="section-title">Помещения для вашего бизнеса</h2>
              <p className="section-sub">Свежие объявления из каталога</p>
            </div>
            <Link to="/catalog" className="btn btn-white btn-outline">Весь каталог</Link>
          </div>
          {featured.length ? (
            <div className="grid-3">{featured.map((p) => <PropertyCard key={p.id} property={p} />)}</div>
          ) : (
            <div className="empty">Объявления появятся, когда будет запущен бэкенд.</div>
          )}
        </div>
      </section>

      <section className="cta">
        <div className="container">
          <h2>Не знаете, с чего начать?</h2>
          <p>Расскажите ИИ-помощнику о своём бизнесе — он найдёт подходящие варианты.</p>
          <Link to="/assistant" className="btn btn-white">Спросить ИИ</Link>
        </div>
      </section>

      <section className="section">
        <div className="container">
          <div className="eyebrow">Доверие и прозрачность</div>
          <h2 className="section-title navy spaced">Безопасность — на каждом этапе сделки.</h2>
          <div className="grid-2">
            <div className="trust-card trust-blue">
              <h3>Паспорт проверенного объекта</h3>
              <p className="muted">У каждого объявления — статус проверки и список подтверждённых данных.</p>
              {["Личность собственника", "Право сдачи помещения", "Адрес и актуальность объявления"].map((t) => (
                <div key={t} className="check-row">✓ <span>{t}</span></div>
              ))}
              <p className="note">Пример интерфейса проверки, не результат реальной верификации.</p>
            </div>
            <div className="trust-card trust-green">
              <h3>Прямой контакт. Понятные условия.</h3>
              {[
                ["Проверенные документы", "Сверка личности и полномочий владельца."],
                ["Прозрачная сделка", "Условия аренды и платежей видны заранее."],
                ["Подтверждённые отзывы", "Отзывы только от участников состоявшихся сделок."],
              ].map(([t, d], i) => (
                <div key={t} className="step-row">
                  <span className="step-num">0{i + 1}</span>
                  <div><strong>{t}</strong><p>{d}</p></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
