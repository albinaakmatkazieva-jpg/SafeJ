# SafeJ — frontend

React + Vite. Каталог коммерческих помещений, страница объявления и AI-подбор помещения под бизнес.

## Запуск

Нужен Node.js 18+ и запущенный бэкенд на `http://localhost:8080`
(для страницы подбора ещё и AI-сервис на `http://localhost:8000`).

```bash
cd frontend
npm install
npm run dev
```

Откройте http://localhost:5173.

Запросы к `/api` Vite перенаправляет на бэкенд, поэтому CORS не нужен.
Другой адрес бэкенда указывается в файле `.env`: `VITE_BACKEND_URL=http://...` (пример в `.env.example`).

## Страницы

| Путь | Что делает | API |
|---|---|---|
| `/` | Главная: каталог, поиск, фильтры | `GET /api/properties`, `GET /api/properties/search?district=&maxPrice=&minArea=` |
| `/property/:id` | Страница объявления | `GET /api/properties/{id}` |
| `/match` | Подбор помещения под бизнес | `POST /api/ai/match` |

Фильтр по типу помещения, текстовый поиск и сортировка работают на клиенте.

## Структура

```
src/
  services/propertyService.js   запросы к API
  components/                   Header, SearchBar, FilterPanel, PropertyCard, MatchResultCard
  pages/                        Home, PropertyDetails, Match
  utils/format.js               форматирование цен, площади, справочники
  styles.css
```

## Сборка

```bash
npm run build   # результат в dist/
```
