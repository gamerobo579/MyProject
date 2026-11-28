# Qonys — агрегатор недвижимости Казахстана

Qonys собирает **разрешённые** данные объявлений из внешних источников, приводит их к единому формату и добавляет то, чего
нет в каталогах: экологию района, оценку дорожной нагрузки и инфраструктуру рядом — на карте.
Платформа **не публикует объявления** (формы размещения и кнопки «открыть оригинал» удалены; URL источника хранится только
во внутренней БД для сверки и синхронизации).

```
frontend/   React 18 + TypeScript + Vite + React Router        → http://127.0.0.1:5173 (dev)
backend/    FastAPI + SQLAlchemy 2 (SQLite для разработки, PostgreSQL для продакшена)  → http://127.0.0.1:8000
designs/    исходные макеты (PNG + описание дизайн-системы)
docs/       источники данных, юридические заметки
```

## Быстрый старт

Нужны Python ≥ 3.12 (проверено на 3.14) и Node ≥ 20.

```bash
cp .env.example .env                       # затем отредактируйте (см. ниже); .env в git не попадает

# backend
cd backend
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000        # БД создаётся автоматически

# frontend (в другом терминале)
cd frontend
npm install
npm run dev                                # http://127.0.0.1:5173, /api проксируется на :8000
```

Или одной командой: `scripts/dev.sh` (запускает оба процесса, Ctrl+C останавливает).

Первое наполнение данными (если `SYNC_ENABLED=false`, иначе фон сделает это сам через ~5 с после старта):

```bash
cd backend && .venv/bin/python -m app.tasks.sync --enrich      # синхронизация включённых источников + окружение/экология
```

**Продакшен одним процессом**: `npm run build` в `frontend/`, затем `uvicorn` отдаёт и API, и `frontend/dist`.
**Docker**: `docker compose up --build` (PostgreSQL + приложение на :8000; см. `docker-compose.yml`; не проверялось на этой машине — нет Docker).
**PostgreSQL**: `DATABASE_URL=postgresql://user:pass@host/db`; перенос данных из SQLite:
`python backend/scripts/sqlite_to_postgres.py sqlite:///backend/qonys.db postgresql://…`

## Что подключено на самом деле

| Источник | Статус | Как получаем данные |
|---|---|---|
| **korter.kz** | работает (включается `KORTER_ENABLED=true`) | публичные страницы: JSON внутри HTML списков и карточек; робот представляется в User-Agent, соблюдает robots.txt, пауза 1,5 с. Номер телефона у Korter скрыт за кнопкой — **не извлекается** |
| krisha.kz | выключен | Условия запрещают автоматический сбор без письменного разрешения Kolesa. Подключение — только через выданный фид `KRISHA_FEED_URL` (YRL XML / JSON) |
| olx.kz | выключен | Официальный Partner API не отдаёт чужие объявления. Нужен фид по договору `OLX_FEED_URL` |
| **OpenStreetMap** (Leaflet) | работает без ключа, **карта по умолчанию**, пока нет ключа Яндекса | растровые тайлы OSM, кластеры, превью, окружение. Живых пробок нет — интерфейс прямо об этом говорит |
| Яндекс Карты | JS API + HTTP-геокодер | нужен ключ; даёт слой **живых пробок**. Переключатель «Яндекс / OpenStreetMap» на карте |
| OpenStreetMap (Overpass) | работает без ключа | школы, садики, клиники, аптеки, магазины, ТЦ, остановки, парки, вузы, кафе, спорт, главные дороги, промзоны |
| sensor.community | работает без ключа | реальные измерения PM2.5/PM10 (среднесуточные) |
| Open-Meteo / Copernicus CAMS | работает без ключа | **модель** PM (ячейка ≈ 11 км) — помечается как «модель», когда нет датчиков |
| Нацбанк РК | работает без ключа | курс USD/KZT для фильтра цены |

Подробности, условия использования, проверенные и отклонённые порталы (kn.kz, homsters, ReefAPI) — в [`docs/DATA_SOURCES.md`](docs/DATA_SOURCES.md);
готовые письма с запросом фидов/разрешений — [`docs/PERMISSION_REQUESTS.md`](docs/PERMISSION_REQUESTS.md).
**Важно:** условия korter.kz (§5.3) разрешают роботов, которые идентифицируют себя и соблюдают robots.txt, но в том же пункте
запрещают «scraping technology». Это неоднозначно — для коммерческого запуска получите письменное разрешение
(письма — `docs/PERMISSION_REQUESTS.md`). Телефоны продавцов появятся в карточках, когда будет подключён авторизованный фид.

## Ключи и переменные окружения

Полный список с пояснениями — [`.env.example`](.env.example). Главное:

| Переменная | Для чего | Без неё |
|---|---|---|
| `VITE_MAP_PROVIDER` | `auto` (по умолчанию: Яндекс при наличии ключа, иначе OSM, посетитель может переключить), `yandex` или `osm` (без переключателя) | `auto` |
| `VITE_MAP_TILES_URL`, `VITE_MAP_TILES_ATTRIBUTION` | тайлы для OSM-карты. По умолчанию — сервер OpenStreetMap: годится для разработки и небольшой нагрузки ([политика](https://operations.osmfoundation.org/policies/tiles/)); для продакшена возьмите провайдера (MapTiler, Stadia, Thunderforest…) и укажите его атрибуцию | сервер OSM |
| `VITE_YANDEX_MAPS_API_KEY` | Яндекс Карты JS API (публичный ключ, ограничьте по домену) | при выборе Яндекса — тестовый режим с плашкой «ключ не задан»; для продакшена нужен ключ и лицензия |
| `YANDEX_GEOCODER_KEY` | геокодирование объявлений без координат (только сервер) | запасной вариант — OSM Nominatim; координаты помечаются точностью |
| `KRISHA_FEED_URL`, `OLX_FEED_URL`, `EXTRA_FEEDS` | авторизованные фиды | источник остаётся видимо выключенным |
| `DATABASE_URL`, `SECRET_KEY`, `ADMIN_TOKEN` | БД, подпись токенов входа, админ-API | SQLite-файл, ключ разработки (с предупреждением в логе), админ-API выключен |

Живые пробки Яндекса показываются слоем карты (балл города 0–10 и время замера) — **только при выбранной карте Яндекс**; на OSM-карте кнопки пробок скрыты, а в разделе «Трафик» объекта сказано, почему. Яндекс не отдаёт значение для
конкретного дома, поэтому «Трафик» в карточке — это **явно подписанная оценка по классам ближайших дорог OSM**, а не онлайн-пробки.

## Страницы

`/` главная · `/search` поиск + фильтры (URL хранит фильтры, сортировку и страницу) · `/map` карта с кластерами и превью ·
`/property/:id` объект · `/favorites` избранное (localStorage, при входе переносится в аккаунт) · `/compare` сравнение до 4 объектов ·
`/about` источники, методика, ограничения · `/auth` вход.

Карточка объекта везде одинакова: **фото → телефон продавца (tel:) → цена → название → адрес → характеристики → экология и трафик → источник**.
Если источник не публикует номер открыто, показывается «Номер не указан».

## Проверка

```bash
cd backend
.venv/bin/python -m pytest tests -q                        # 120+ тестов на временной БД, сети не нужно
TEST_DATABASE_URL=postgresql://user:pass@host/db .venv/bin/python -m pytest tests -q    # тот же набор на PostgreSQL (таблицы пересоздаются!)
QONYS_API=http://127.0.0.1:8000 .venv/bin/python -m pytest tests/test_live_data.py -v    # целостность реальных данных на запущенном сервере
cd ../frontend && npm run build                            # tsc + vite build
```

Тестовые данные (`backend/tests/fixtures/feed.xml`) — вымышленные объявления на `example.test`; они используются только во
временных БД тестов и не попадают в рабочую базу.

## Эксплуатация

* Синхронизация: цикл внутри API (`SYNC_ENABLED=true`, интервал `SYNC_INTERVAL_MIN`) либо `python -m app.tasks.sync` из cron.
* Статус источников и последняя ошибка — `/api/meta` и страница «Как это работает»; недоступный источник не ломает остальные.
* Надёжность записей: `verified` / `outdated` (не перепроверялось > `STALE_AFTER_HOURS`) / `source_unavailable` (последняя попытка источника
  не удалась) / `removed` (источник больше не публикует; из поиска исчезает).
* Админ-API (`X-Admin-Token`): `POST /api/admin/sync/{source}`, `POST /api/admin/enrich`.

## Известные ограничения

* Реальных объявлений — столько, сколько отдаёт Korter публично (≈ 130, в основном Алматы и Астана; в остальных городах Korter публикует почти
  исключительно планировки новостроек без отдельных объявлений). Аренды у Korter нет — фильтр аренды работает, но данных нет до подключения фидов.
* Телефоны: пока нет авторизованных фидов — «Номер не указан» везде.
* Нет PostGIS: фильтр по области карты — обычный bbox по индексированным lat/lon; для масштаба в сотни тысяч объявлений стоит перейти на PostGIS.
* Экология: датчиков sensor.community в Казахстане мало; чаще оценка — модельная (помечена). Без датчиков и модели — «Недостаточно данных».
* Расстояния до инфраструктуры — по прямой; полнота зависит от OpenStreetMap.

## Как запускать
Arch Linux

cd ~/Hackathons/MyProject
scripts/dev.sh

Then open http://127.0.0.1:5173.

To run them separately, use two terminals:


terminal 1: API
cd ~/Hackathons/MyProject/backend
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000

terminal 2: frontend
cd ~/Hackathons/MyProject/frontend
npm run dev

The API doesn't auto-reload, so restart it after backend edits.

To run it as a single process, build the frontend and let the API serve it:


cd ~/Hackathons/MyProject/frontend && npm run build
cd ../backend && .venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000

Then open http://127.0.0.1:8000.

Windows

How to Launch Qonys on Windows
1. Open the project
Open PowerShell and navigate to your Qonys project folder.
2. Start the backend
Open the first PowerShell window and enter these commands:

cd "$HOME\Downloads\MyProject\backend"
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 127.0.0.1 --port 8000



Keep this window open.
3. Start the frontend
Open a second PowerShell window and enter:

cd "$HOME\Downloads\MyProject\frontend"
npm run dev



Keep this window open too.
4. Open the website
Open your browser and visit:

**http://127.0.0.1:5173**
Alternative: Run everything through one server
First, build the frontend:

cd "$HOME\Downloads\MyProject\frontend"
npm run build



Then start the backend:

cd ..\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 127.0.0.1 --port 8000



Open **http://127.0.0.1:8000**.
Important notes
- Make sure Python and Node.js are installed.
- Install backend dependencies using pip install -r requirements.txt inside the activated backend environment.
- Install frontend dependencies using npm install inside the frontend folder.
- If PowerShell blocks activation, run Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass.
- Restart the backend manually after making backend changes.
- Press Ctrl + C in each terminal to stop the servers
