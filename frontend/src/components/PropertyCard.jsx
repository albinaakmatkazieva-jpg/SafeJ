import { useState } from "react";
import { Link } from "react-router-dom";
import { formatArea, formatPrice, imageList, pricePerM2, propertyTypeLabel } from "../utils/format.js";

export function Photo({ src, alt, className }) {
  const [broken, setBroken] = useState(false);
  if (!src || broken) {
    return (
      <div className={`photo-placeholder ${className || ""}`} aria-label="Нет фото">
        <svg width="40" height="40" viewBox="0 0 24 24" aria-hidden="true">
          <path d="M4 20V9l8-5 8 5v11H4z" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinejoin="round" />
          <rect x="9.5" y="13" width="5" height="7" fill="none" stroke="currentColor" strokeWidth="1.5" />
        </svg>
      </div>
    );
  }
  return <img src={src} alt={alt} className={className} loading="lazy" onError={() => setBroken(true)} />;
}

export default function PropertyCard({ property }) {
  const photo = imageList(property.imageUrl)[0];
  const perM2 = pricePerM2(property.price, property.area);

  return (
    <Link to={`/property/${property.id}`} className="card">
      <div className="card-photo">
        <Photo src={photo} alt={property.title} />
        {property.verified && <span className="badge badge-verified">Проверено</span>}
      </div>
      <div className="card-body">
        <div className="card-type">{propertyTypeLabel(property.propertyType)}</div>
        <h3 className="card-title">{property.title}</h3>
        <div className="card-price">{formatPrice(property.price)}</div>
        <div className="card-meta">
          {formatArea(property.area) && <span>{formatArea(property.area)}</span>}
          {perM2 && <span>{perM2}</span>}
        </div>
        {property.district && <div className="card-district">{property.district}</div>}
      </div>
    </Link>
  );
}
