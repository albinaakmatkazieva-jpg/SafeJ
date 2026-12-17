import { useState } from "react";
import { Link } from "react-router-dom";
import AuthPanel from "../components/AuthPanel.jsx";

// Accounts are not in the backend yet: these screens show the planned flow only.
function Notice() {
  return <div className="info">Вход и регистрация появятся, когда на бэкенде будут аккаунты. Сейчас каталог и подбор доступны без входа.</div>;
}

export function Login() {
  const [sent, setSent] = useState(false);
  return (
    <div className="auth-page">
      <div className="container auth-grid">
        <AuthPanel />
        <form className="auth-card" onSubmit={(e) => { e.preventDefault(); setSent(true); }}>
          <h2>Войти в SafeJ</h2>
          <label className="field">
            <span>Телефон или email</span>
            <input required autoComplete="username" placeholder="Введите данные" />
          </label>
          <label className="field">
            <span>Пароль</span>
            <input required type="password" autoComplete="current-password" placeholder="Введите пароль" />
          </label>
          {sent && <Notice />}
          <button className="btn btn-lime btn-block" type="submit">Войти</button>
          <Link to="/register" className="btn btn-white btn-outline btn-block">Создать аккаунт</Link>
        </form>
      </div>
    </div>
  );
}

export function Register() {
  const [sent, setSent] = useState(false);
  return (
    <div className="auth-page">
      <div className="container auth-grid">
        <AuthPanel />
        <form className="auth-card" onSubmit={(e) => { e.preventDefault(); setSent(true); }}>
          <h2>Создать аккаунт</h2>
          <label className="field"><span>Имя</span><input required autoComplete="name" placeholder="Введите имя" /></label>
          <label className="field"><span>Телефон</span><input required type="tel" autoComplete="tel" placeholder="+996 ___ __ __ __" /></label>
          <label className="field"><span>Email</span><input type="email" autoComplete="email" placeholder="name@example.com" /></label>
          <label className="field"><span>Пароль</span><input required type="password" minLength={8} autoComplete="new-password" placeholder="Не менее 8 символов" /></label>
          <label className="checkbox"><input type="checkbox" required /> Принимаю условия использования</label>
          {sent && <Notice />}
          <button className="btn btn-lime btn-block" type="submit">Зарегистрироваться</button>
          <Link to="/login" className="btn btn-white btn-outline btn-block">Уже есть аккаунт</Link>
        </form>
      </div>
    </div>
  );
}
