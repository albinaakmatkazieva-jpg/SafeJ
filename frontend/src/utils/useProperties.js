import { useEffect, useState } from "react";
import { getAllProperties } from "../services/propertyService.js";

// Loads all listings once per page load and shares them between pages
let cache = null;

export default function useProperties() {
  const [state, setState] = useState({ data: cache || [], loading: !cache, error: "" });

  useEffect(() => {
    if (cache) return;
    getAllProperties()
      .then((data) => {
        cache = data;
        setState({ data, loading: false, error: "" });
      })
      .catch(() => setState({ data: [], loading: false, error: "Не удалось загрузить объявления. Проверьте, что бэкенд запущен." }));
  }, []);

  return state;
}
