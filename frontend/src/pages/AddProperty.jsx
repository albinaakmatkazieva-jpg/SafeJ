import { useState } from "react";
import { useNavigate } from "react-router-dom";
import AuthPanel from "../components/AuthPanel.jsx";
import { createProperty } from "../services/propertyService.js";
import { PROPERTY_TYPES } from "../utils/format.js";

const INITIAL = { title: "", district: "", address: "", area: "", price: "", propertyType: "", description: "" };

export default function AddProperty() {
  const navigate = useNavigate();
  const [form, setForm] = useState(INITIAL);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const set = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const created = await createProperty({
        title: form.title.trim(),
        district: form.district.trim(),
        address: form.address.trim() || null,
        area: Number(form.area),
        price: Number(form.price),
        propertyType: form.propertyType || "other",
        description: form.description.trim() || null,
        verified: false,
      });
      navigate(`/property/${created.id}`);
    } catch (err) {
      setError(err.status === 400 ? "Проверьте поля: название, район, площадь и цена обязательны." : "Не удалось сохранить объявление. Проверьте, что бэкенд запущен.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="auth-page">
      <div className="container auth-grid">
        <AuthPanel />
        <form className="auth-card" onSubmit={submit}>
          <h2>Новое объявление</h2>
          <label className="field">
            <span>Название</span>
            <input required maxLength={150} placeholder="Офис в центре" value={form.title} onChange={set("title")} />
          </label>
          <label className="field">
            <span>Район</span>
            <input required maxLength={100} placeholder="Например, Ленинский" value={form.district} onChange={set("district")} />
          </label>
          <label className="field">
            <span>Адрес</span>
            <input maxLength={200} placeholder="Укажите адрес" value={form.address} onChange={set("address")} />
          </label>
          <div className="range">
            <label className="field">
              <span>Площадь, м²</span>
              <input required type="number" min="1" max="100000" value={form.area} onChange={set("area")} />
            </label>
            <label className="field">
              <span>Цена в месяц, сом</span>
              <input required type="number" min="1" max="100000000" value={form.price} onChange={set("price")} />
            </label>
          </div>
          <label className="field">
            <span>Тип объекта</span>
            <select value={form.propertyType} onChange={set("propertyType")}>
              <option value="">Выберите тип</option>
              {Object.entries(PROPERTY_TYPES).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
          </label>
          <label className="field">
            <span>Описание</span>
            <textarea rows={4} maxLength={3000} placeholder="Вытяжка, отдельный вход, парковка…" value={form.description} onChange={set("description")} />
          </label>
          {error && <div className="alert">{error}</div>}
          <p className="note">Далее: фото и видео, проверка владельца, модерация.</p>
          <button className="btn btn-lime btn-block" type="submit" disabled={busy}>{busy ? "Сохраняем…" : "Опубликовать"}</button>
        </form>
      </div>
    </div>
  );
}
