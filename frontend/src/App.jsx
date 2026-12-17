import { Navigate, Route, Routes } from "react-router-dom";
import Header from "./components/Header.jsx";
import Footer from "./components/Footer.jsx";
import Home from "./pages/Home.jsx";
import Catalog from "./pages/Catalog.jsx";
import PropertyDetails from "./pages/PropertyDetails.jsx";
import Assistant from "./pages/Assistant.jsx";
import AddProperty from "./pages/AddProperty.jsx";
import { Login, Register } from "./pages/Auth.jsx";
import NotFound from "./pages/NotFound.jsx";

export default function App() {
  return (
    <>
      <Header />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/catalog" element={<Catalog />} />
          <Route path="/property/:id" element={<PropertyDetails />} />
          <Route path="/assistant" element={<Assistant />} />
          <Route path="/match" element={<Navigate to="/assistant" replace />} />
          <Route path="/add" element={<AddProperty />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </main>
      <Footer />
    </>
  );
}
