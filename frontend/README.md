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

Картинки из макета дизайнера кладутся в `public/`: `hero.jpg` (фото в первом блоке главной) и `hero-bg.jpg` (фон первого блока). Пока их нет, вместо фото показывается снимок из объявления, а вместо фона — градиент.

Запросы к `/api` Vite перенаправляет на бэкенд, поэтому CORS не нужен.
Другой адрес бэкенда указывается в файле `.env`: `VITE_BACKEND_URL=http://...` (пример в `.env.example`).

## Страницы

| Путь | Что делает | API |
|---|---|---|
| `/` | Главная: поиск, преимущества, свежие объявления | `GET /api/properties` |
| `/catalog` | Каталог с фильтрами | `GET /api/properties/search?district=&maxPrice=&minArea=` |
| `/property/:id` | Страница объекта | `GET /api/properties/{id}` |
| `/assistant` | ИИ-помощник: запрос текстом → подбор | `POST /api/ai/match` |
| `/add` | Новое объявление | `POST /api/properties` |
| `/login`, `/register` | Экраны входа (аккаунтов на бэкенде пока нет) | — |

Тип бизнеса, диапазоны цены и площади и удобства (вытяжка, парковка и т. д.) фильтруются на клиенте; удобства определяются по тексту объявления.

## Структура

```
src/
  services/propertyService.js   запросы к API
  components/                   Header, Footer, PropertyCard, Photo, AuthPanel
  pages/                        Home, Catalog, PropertyDetails, Assistant, AddProperty, Auth
  utils/format.js               форматирование, справочники, удобства из текста
  utils/parseRequest.js         разбор текстового запроса для ИИ-помощника
  styles.css
```

## Сборка

```bash
npm run build   # результат в dist/
```
