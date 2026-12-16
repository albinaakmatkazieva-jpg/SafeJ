import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <div className="container page-message">
      <h1>Страница не найдена</h1>
      <Link to="/" className="btn btn-lime">На главную</Link>
    </div>
  );
}
