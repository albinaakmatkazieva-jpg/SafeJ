import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { Photo } from "../components/PropertyCard.jsx";
import { getPropertyById } from "../services/propertyService.js";
import { formatArea, formatPrice, imageList, pricePerM2, propertyTypeLabel } from "../utils/format.js";

export default function PropertyDetails() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [property, setProperty] = useState(null);
  const [error, setError] = useState("");
  const [active, setActive] = useState(0);

  useEffect(() => {
    setProperty(null);
    setError("");
    setActive(0);
    window.scrollTo(0, 0);
    getPropertyById(id)
      .then(setProperty)
      .catch((e) => setError(e.status === 404 ? "Объявление не найдено" : "Не удалось загрузить объявление"));
  }, [id]);

  if (error) {
    return (
      <div className="container page-message">
        <h1>{error}</h1>
        <Link to="/" className="btn btn-primary">Вернуться в каталог</Link>
      </div>
    );
  }

  if (!property) {
    return <div className="container page-message"><div className="spinner" aria-label="Загрузка" /></div>;
  }

  const photos = imageList(property.imageUrl);
  const perM2 = pricePerM2(property.price, property.area);

  return (
    <div className="container details">
      <button className="back" onClick={() => (window.history.length > 1 ? navigate(-1) : navigate("/"))}>
        ← Назад
      </button>

      <div className="details-grid">
        <div>
          <div className="gallery-main">
            <Photo src={photos[active]} alt={property.title} />
          </div>
          {photos.length > 1 && (
            <div className="thumbs">
              {photos.slice(0, 10).map((src, i) => (
                <button key={src} className={i === active ? "thumb active" : "thumb"} onClick={() => setActive(i)} aria-label={`Фото ${i + 1}`}>
                  <Photo src={src} alt="" />
                </button>
              ))}
            </div>
          )}

          <section className="details-section">
            <h2>Описание</h2>
            <p className="description">{property.description || "Описание не указано."}</p>
          </section>
        </div>

        <aside className="details-side">
          <div className="side-card">
            <div className="card-type">{propertyTypeLabel(property.propertyType)}</div>
            <h1 className="details-title">{property.title}</h1>
            {property.verified && <span className="badge badge-verified inline">Проверено</span>}
            <div className="details-price">{formatPrice(property.price)}</div>
            {perM2 && <div className="muted">{perM2}</div>}

            <dl className="facts">
              {formatArea(property.area) && (<><dt>Площадь</dt><dd>{formatArea(property.area)}</dd></>)}
              {property.district && (<><dt>Район</dt><dd>{property.district}</dd></>)}
              {property.address && (<><dt>Адрес</dt><dd>{property.address}</dd></>)}
              <dt>Номер</dt><dd>#{property.id}</dd>
            </dl>

            <Link to="/match" className="btn btn-accent btn-block">Подобрать похожие под мой бизнес</Link>
          </div>
        </aside>
      </div>
    </div>
  );
}
