import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import Photo from "../components/Photo.jsx";
import { getPropertyById } from "../services/propertyService.js";
import { detectFeatures, districtName, detectPowerKw, formatArea, formatPrice, imageList, pricePerM2, propertyTypeLabel } from "../utils/format.js";

function loadSaved() {
  try {
    return JSON.parse(localStorage.getItem("safej_saved") || "[]");
  } catch {
    return [];
  }
}

function storeSaved(list) {
  try {
    localStorage.setItem("safej_saved", JSON.stringify(list));
  } catch {
    /* storage unavailable: keep in memory only */
  }
}

export default function PropertyDetails() {
  const { id } = useParams();
  const [property, setProperty] = useState(null);
  const [error, setError] = useState("");
  const [active, setActive] = useState(0);
  const [saved, setSaved] = useState(() => loadSaved().includes(String(id)));
  const [contactNote, setContactNote] = useState(false);

  useEffect(() => {
    setProperty(null);
    setError("");
    setActive(0);
    setContactNote(false);
    setSaved(loadSaved().includes(String(id)));
    window.scrollTo(0, 0);
    getPropertyById(id)
      .then(setProperty)
      .catch((e) => setError(e.status === 404 ? "Объявление не найдено" : "Не удалось загрузить объявление"));
  }, [id]);

  const toggleSave = () => {
    const list = loadSaved().filter((x) => x !== String(id));
    if (!saved) list.push(String(id));
    storeSaved(list);
    setSaved(!saved);
  };

  if (error) {
    return (
      <div className="container page-message">
        <h1>{error}</h1>
        <Link to="/catalog" className="btn btn-lime">Вернуться в каталог</Link>
      </div>
    );
  }
  if (!property) return <div className="container page-message"><div className="spinner" aria-label="Загрузка" /></div>;

  const photos = imageList(property.imageUrl);
  const features = detectFeatures(property);
  const has = (k) => (features.includes(k) ? "Есть" : "Не указано");
  const kw = detectPowerKw(property);
  const specs = [
    ["Площадь", formatArea(property.area) || "—"],
    ["Цена за м²", pricePerM2(property.price, property.area) || "—"],
    ["Тип", propertyTypeLabel(property.propertyType)],
    ["Электричество", kw ? `${kw} кВт` : "Не указано"],
    ["Вытяжка", has("ventilation")],
    ["Парковка", has("parking")],
    ["Вход", features.includes("separate_entrance") ? "Отдельный" : "Не указано"],
    ["Санузел", has("bathroom")],
  ];
  // The main photo is the one clicked; the three small tiles show the next ones
  const others = photos.filter((_, i) => i !== active).slice(0, 3);

  return (
    <>
      <section className="container page">
        <div className="breadcrumbs">
          <Link to="/catalog">Каталог</Link> / <span>Коммерческие помещения</span> / <span>Объект #{property.id}</span>
        </div>
        <h1 className="page-title">
          {property.title}
          {formatArea(property.area) && <span className="title-area"> · {formatArea(property.area)}</span>}
        </h1>
        <p className="section-sub">{[districtName(property.district), property.address, "Бишкек"].filter(Boolean).join(", ")}</p>

        <div className="object-grid">
          <div>
            <div className="gallery-main">
              <Photo src={photos[active]} alt={property.title} label="Основное фото помещения" hint="Владелец ещё не добавил фото" />
            </div>
            <div className="gallery-row">
              {[0, 1, 2].map((i) => {
                const src = others[i];
                return src ? (
                  <button key={src} className="gallery-thumb" onClick={() => setActive(photos.indexOf(src))} aria-label={`Фото ${i + 2}`}>
                    <Photo src={src} />
                  </button>
                ) : (
                  <div key={i} className="gallery-thumb">
                    <Photo label={i === 2 ? "Видео владельца" : `Фото 0${i + 2}`} hint="Место для реального медиа" />
                  </div>
                );
              })}
            </div>
          </div>

          <aside className="price-card">
            {property.verified && <span className="badge">Проверен</span>}
            <div className="price-big">{formatPrice(property.price)}</div>
            <p className="muted small">Комиссия и условия уточняются до заключения договора.</p>
            <button className="btn btn-lime" onClick={() => setContactNote(true)}>Связаться с владельцем</button>
            {contactNote && <p className="info">Контакты владельца откроются после входа и проверки личности.</p>}
            <button className={`btn btn-white btn-outline ${saved ? "saved" : ""}`} onClick={toggleSave}>
              {saved ? "Сохранено ✓" : "Сохранить объект"}
            </button>
            <hr />
            <h3>Собственник</h3>
            <p className="muted small">Имя и фото после проверки личности</p>
          </aside>
        </div>
      </section>

      <section className="section section-blue">
        <div className="container">
          <h2 className="section-title">Характеристики</h2>
          <p className="section-sub">Удобства определены по тексту объявления — уточняйте у владельца.</p>
          <div className="specs">
            {specs.map(([k, v]) => (
              <div key={k} className="spec"><span>{k}</span><strong>{v}</strong></div>
            ))}
          </div>
        </div>
      </section>

      <section className="section">
        <div className="container narrow">
          <h2 className="section-title">Описание</h2>
          <p className="description">{property.description || "Описание не указано."}</p>
          <div className="object-cta">
            <span>Ищете похожее под свой бизнес?</span>
            <Link to="/assistant" className="btn btn-lime">Спросить ИИ-помощника</Link>
          </div>
        </div>
      </section>
    </>
  );
}
