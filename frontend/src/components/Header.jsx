import { Link, NavLink } from "react-router-dom";

export default function Header() {
  return (
    <header className="header">
      <div className="container header-inner">
        <Link to="/" className="logo" aria-label="SafeJ — на главную">
          <svg width="28" height="28" viewBox="0 0 32 32" aria-hidden="true">
            <rect width="32" height="32" rx="8" fill="#F26B1D" />
            <path d="M16 7 L25 14 V25 H7 V14 Z" fill="none" stroke="#fff" strokeWidth="2.5" strokeLinejoin="round" />
            <circle cx="16" cy="18" r="2.6" fill="#fff" />
          </svg>
          <span>SafeJ</span>
        </Link>
        <nav className="nav">
          <NavLink to="/" end>Каталог</NavLink>
          <NavLink to="/match" className="nav-cta">Подбор под бизнес</NavLink>
        </nav>
      </div>
    </header>
  );
}
