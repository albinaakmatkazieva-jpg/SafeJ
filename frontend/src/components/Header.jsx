import { useEffect, useState } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";

const LINKS = [
  ["/catalog", "Каталог"],
  ["/assistant", "ИИ-помощник"],
];

export default function Header() {
  const [open, setOpen] = useState(false);
  const location = useLocation();

  // Close the mobile menu after navigation
  useEffect(() => setOpen(false), [location.pathname]);

  return (
    <header className="header">
      <div className="container header-inner">
        <div className="header-left">
          <Link to="/" className="logo">SafeJ.</Link>
          <nav className="nav">
            {LINKS.map(([to, label]) => <NavLink key={to} to={to}>{label}</NavLink>)}
          </nav>
        </div>
        <div className="header-right">
          <Link to="/login" className="btn btn-white">Профиль</Link>
          <Link to="/add" className="btn btn-lime">Сдать помещение</Link>
          <button
            type="button"
            className="menu-btn"
            aria-label={open ? "Закрыть меню" : "Открыть меню"}
            aria-expanded={open}
            onClick={() => setOpen(!open)}
          >
            <svg width="22" height="22" viewBox="0 0 24 24" aria-hidden="true">
              {open ? (
                <path d="M6 6l12 12M18 6L6 18" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
              ) : (
                <path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" strokeWidth="2" strokeLinecap="round" />
              )}
            </svg>
          </button>
        </div>
      </div>
      <nav className={`mobile-menu ${open ? "open" : ""}`}>
        {LINKS.map(([to, label]) => <NavLink key={to} to={to}>{label}</NavLink>)}
        <NavLink to="/login">Профиль</NavLink>
      </nav>
    </header>
  );
}
