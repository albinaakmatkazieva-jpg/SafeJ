import { Link } from "react-router-dom";
import { Photo } from "./PropertyCard.jsx";
import { formatArea, formatPrice, propertyTypeLabel, safeExternalUrl } from "../utils/format.js";

function scoreClass(score) {
  if (score >= 80) return "score-high";
  if (score >= 60) return "score-mid";
  return "score-low";
}

export default function MatchResultCard({ result, rank }) {
  const source = safeExternalUrl(result.url);
  return (
    <article className="match-card">
      <div className="match-photo">
        <Photo src={result.photo} alt={result.title} />
        <span className="match-rank">#{rank}</span>
      </div>
      <div className="match-body">
        <div className="match-head">
          <div>
            <div className="card-type">{propertyTypeLabel(result.property_type)}</div>
            <h3 className="match-title">{result.title}</h3>
            <div className="card-meta">
              <strong>{formatPrice(result.price_kgs)}</strong>
              {formatArea(result.area_m2) && <span>{formatArea(result.area_m2)}</span>}
              {result.district && <span>{result.district}</span>}
            </div>
          </div>
          <div className={`score ${scoreClass(result.match_score)}`} title="Совпадение с запросом">
            <span className="score-value">{result.match_score}%</span>
            <span className="score-label">совпадение</span>
          </div>
        </div>

        {result.reasons?.length > 0 && (
          <ul className="reasons">
            {result.reasons.map((r, i) => <li key={i}>{r}</li>)}
          </ul>
        )}
        {result.warnings?.length > 0 && (
          <ul className="warnings">
            {result.warnings.map((w, i) => <li key={i}>{w}</li>)}
          </ul>
        )}

        <div className="match-actions">
          <Link to={`/property/${result.listing_id}`} className="btn btn-primary btn-sm">Подробнее</Link>
          {source && (
            <a href={source} target="_blank" rel="noopener noreferrer" className="btn btn-ghost btn-sm">
              Объявление на сайте
            </a>
          )}
        </div>
      </div>
    </article>
  );
}
