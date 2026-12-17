import { Link } from "react-router-dom";
import Photo from "./Photo.jsx";
import { TEXT_FEATURES, detectFeatures, districtName, detectPowerKw, formatArea, formatPrice, imageList } from "../utils/format.js";

export function featureLine(p) {
  const parts = detectFeatures(p).map((k) => TEXT_FEATURES[k].label);
  const kw = detectPowerKw(p);
  if (kw) parts.push(`${kw} кВт`);
  return parts.slice(0, 3).join(" · ");
}

export function subtitle(p) {
  return [districtName(p.district), formatArea(p.area)].filter(Boolean).join(" · ");
}

export default function PropertyCard({ property }) {
  const photo = imageList(property.imageUrl)[0];
  const features = featureLine(property);

  return (
    <Link to={`/property/${property.id}`} className="pcard">
      <div className="pcard-photo">
        <Photo src={photo} alt={property.title} />
      </div>
      {property.verified && <span className="badge">Проверен</span>}
      <h3 className="pcard-title">{property.title}</h3>
      <div className="pcard-sub">{subtitle(property)}</div>
      <div className="pcard-price">{formatPrice(property.price)}</div>
      {features && <div className="pcard-features">{features}</div>}
    </Link>
  );
}
