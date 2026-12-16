import { Link, NavLink } from "react-router-dom";

export default function Header() {
  return (
    <header className="header">
      <div className="container header-inner">
        <div className="header-left">
          <Link to="/" className="logo">SafeJ.</Link>
          <nav className="nav">
            <NavLink to="/catalog">Каталог</NavLink>
            <NavLink to="/assistant">ИИ-помощник</NavLink>
          </nav>
        </div>
        <div className="header-right">
          <Link to="/login" className="btn btn-white">Профиль</Link>
          <Link to="/add" className="btn btn-lime">Сдать помещение</Link>
        </div>
      </div>
    </header>
  );
}
