import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer-top">
          <Link to="/" className="logo">SafeJ.</Link>
          <nav className="footer-nav">
            <Link to="/catalog">Каталог</Link>
            <Link to="/assistant">ИИ-помощник</Link>
            <Link to="/add">Сдать помещение</Link>
          </nav>
        </div>
        <p className="footer-meta">Бишкек, Кыргызстан · HACK BISHKEK 2026</p>
        <p className="footer-contacts">Контакты для связи:</p>
        <p className="footer-phone">+996 509 07 21 01</p>
      </div>
    </footer>
  );
}
