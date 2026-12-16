import { Link, Route, Routes } from "react-router-dom";
import Header from "./components/Header.jsx";
import Home from "./pages/Home.jsx";
import PropertyDetails from "./pages/PropertyDetails.jsx";
import Match from "./pages/Match.jsx";

function NotFound() {
  return (
    <div className="container page-message">
      <h1>Страница не найдена</h1>
      <Link to="/" className="btn btn-primary">На главную</Link>
    </div>
  );
}

export default function App() {
  return (
    <>
      <Header />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/property/:id" element={<PropertyDetails />} />
          <Route path="/match" element={<Match />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <footer className="footer">
        <div className="container">SafeJ · аренда коммерческих помещений в Бишкеке · HACK BISHKEK 2026</div>
      </footer>
    </>
  );
}
