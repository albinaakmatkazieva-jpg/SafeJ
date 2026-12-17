import { useState } from "react";

export default function Photo({ src, alt = "", className = "", label = "Фото помещения", hint = "Фото не добавлено" }) {
  const [broken, setBroken] = useState(false);
  if (!src || broken) {
    return (
      <div className={`photo-empty ${className}`}>
        <strong>{label}</strong>
        <span>{hint}</span>
      </div>
    );
  }
  return <img src={src} alt={alt} className={`photo ${className}`} loading="lazy" onError={() => setBroken(true)} />;
}
