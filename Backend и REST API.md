# Backend и REST API AI Coach

> ⚠️ Страница описывает состояние на дату ЛР7. Актуальные цифры и архитектура — [[Лабораторная-8]], [[Лабораторная-9]], [[lr8/architecture|Архитектура ЛР8]].

Страница подробно описывает серверную часть и REST API, реализованные в ходе лабораторной работы «Разработка API и серверной части приложения». Краткий отчёт — на странице [[Лабораторная-7]].

![Архитектура серверной части AI Coach](lr7/backend-architecture.svg)

*Рисунок 1. Архитектура серверной части: клиенты → FastAPI → сервисы и безопасность → PostgreSQL 16; CI/Docker и конфигурация Render.*

---

## 1. Технологический стек и структура

| Компонент | Реализация | Путь в репозитории |
| --- | --- | --- |
| Web-фреймворк | FastAPI + Uvicorn | [app/main.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/main.py) |
| Конфигурация | `pydantic-settings`, чтение переменных окружения и `.env` | [app/core/config.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/core/config.py) |
| Безопасность | bcrypt, JWT HS256 (7 дней), одноразовые токены сброса пароля (SHA-256 в БД) | [app/core/security.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/core/security.py) |
| Ограничение частоты | In-process rate limiter `/api/users/*` (скользящее окно, `429` + `Retry-After`) | [app/core/rate_limit.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/core/rate_limit.py) |
| Зависимости | `get_current_user` (JWT Bearer), `require_admin` (`403` для не-admin) | [app/api/deps.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/api/deps.py) |
| Роутеры | пользователи, `form-data`, каталог упражнений, health | [app/api/](https://github.com/fpmi-hci-2026/AI-Coach-backend/tree/master/app/api/) |
| Бизнес-логика и схемы | Pydantic-схемы, сервисы пользователей и каталога | [app/schemas/](https://github.com/fpmi-hci-2026/AI-Coach-backend/tree/master/app/schemas/), [app/services/](https://github.com/fpmi-hci-2026/AI-Coach-backend/tree/master/app/services/) |
| ORM и БД | SQLAlchemy 2, 14 моделей, PostgreSQL 16, CORS с `expose_headers=["Content-Range"]` | [app/models/models.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/models/models.py), [app/main.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/main.py) |
| Миграции | Alembic, baseline `0001_initial_schema` на 14 таблиц | [alembic/](https://github.com/fpmi-hci-2026/AI-Coach-backend/tree/master/alembic/) |
| Seed и импорт | Идемпотентные скрипты `seed_db.py` и `import_csv.py`, запускаемые entrypoint контейнера | [scripts/seed_db.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/scripts/seed_db.py), [scripts/import_csv.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/scripts/import_csv.py) |

### 1.1. Справочники и импорт датасета

| Показатель | Значение |
| --- | --- |
| Датасет | [Dataset_features.csv](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/data/Dataset_features.csv) — 2909 упражнений, 41 колонка, 34 числовых признака в JSONB `features` |
| Нормализация инвентаря | `E-Z Curl Bar → EZ Curl Bar`, `Other → None` (итого 12 нормализованных единиц) |
| Справочник ограничений | 3 ограничения: `Knee (Колени)`, `Spine (Позвоночник)`, `Shoulder (Плечи)` |
| Слова сложности | 12 слов-модификаторов |
| Профиль весов | Профиль настроек по умолчанию |
| Пользователи seed | Администратор (`admin`) и тестовый пользователь (`user`, уровень `Beginner`, инвентарь `Body Only`/`Dumbbell`/`Bands`, ограничение `Spine (Позвоночник)`) |
| Идемпотентность | Повторный импорт: 0 вставок / 2909 обновлений; повторный seed не создаёт дублей |
| Пароли seed | Только через переменные окружения `SEED_ADMIN_PASSWORD` / `SEED_USER_PASSWORD`; в репозитории паролей нет |

---

## 2. Карта API и реализованные операции

![Карта API AI Coach](lr7/api-flow.svg)

*Рисунок 2. Карта API: аутентификация и профиль, справочники и каталог упражнений, служебные методы и проверка контракта.*

| Метод и путь | Доступ | Назначение | Основные статусы |
| --- | --- | --- | --- |
| `POST /api/users/register` | публичный | Регистрация `{name, email, password}` → `UserOut`, роль `user`, bcrypt, пустые `equipment[]`/`injuries[]` | `201`, `400`, `422`, `429` |
| `POST /api/users/login` | публичный | Вход `application/x-www-form-urlencoded` (`username` = email, `password`) → `{access_token, token_type: "bearer"}`, JWT HS256 7 дней | `200`, `401`, `422`, `429` |
| `GET /api/users/me` | Bearer | Текущий профиль `UserOut` с `level`, `equipment[]`, `injuries[]` | `200`, `401` |
| `PUT /api/users/me/profile` | Bearer | Частичное обновление `level`/`equipment`/`injuries`: отсутствующее или `null` поле не меняется, `[]` очищает, неизвестные значения → `400` | `200`, `400`, `401`, `422` |
| `POST /api/users/password-reset` | публичный | Всегда `202` (не раскрывает существование аккаунта); для существующего email создаёт одноразовый токен TTL 30 мин (в БД SHA-256-хеш, в local/dev токен пишется в лог) | `202`, `422`, `429` |
| `POST /api/users/password-reset/confirm` | публичный | Подтверждение сброса одноразовым токеном и новым паролем 8–128 символов | `200`, `400`, `422`, `429` |
| `GET /api/workouts/form-data` | публичный | Справочники: 17 мышц (`exercises.body_part`), 12 инвентаря, 3 ограничения, `levels`, `types` | `200`, `500` |
| `GET /api/exercises` | публичный | Поиск `q` по названию без учёта регистра, фильтры `body_part`, `equipment`, `level`, `type`, пагинация `skip`/`limit`, заголовок `Content-Range` | `200`, `422` |
| `GET /api/exercises/{exerciseId}` | публичный | Карточка упражнения `Exercise` (описание, мышца, инвентарь, уровень, тип, `is_compound`, `features`) | `200`, `404`, `422` |
| `GET /health`, `GET /health/db` | публичный | Живость сервиса (`{status, version}`) и проверка PostgreSQL (`{status, database}`, `SELECT 1`) | `200`, `503` у `/health/db` |

**Форматы и ограничения:**

- Ошибки — FastAPI `{ "detail": ... }`; для `422` `detail` — массив объектов `{loc, msg, type}`.
- Пароль — 8–128 символов; для паролей длиннее 72 байт UTF-8 используется bcrypt от SHA-256-дайджеста с префиксом `sha256$`.
- `Content-Range` каталога: `exercises 0-49/2909`; для пустой страницы — `exercises */2909` (число после последнего `/` всегда равно общему количеству).
- `CORS` отдаёт браузеру `Content-Range` через `expose_headers`; локальные origin включают `http://localhost:3000` и `http://127.0.0.1:3000`.
- Rate limit `/api/users/*`: `RATE_LIMIT_MAX_REQUESTS=20` за `RATE_LIMIT_WINDOW_SECONDS=60`.

---

## 3. Контракт OpenAPI

- [openapi.yaml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/openapi/openapi.yaml) — OpenAPI 3.0.3, **31 путь / 44 операции**, `operationId` уникальны, 63 `$ref` разрешаются.
- [validate_contract.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/api-tests/validate_contract.py) проверяет структуру спецификации, пути (вне `/api` только `health`), наличие тел у `POST/PUT`, замороженный список `operationId`.
- Swagger UI доступен по адресу `http://127.0.0.1:8000/docs`.

Фактический вывод проверки контракта:

```text
paths=31 operations=44 unique_operation_ids=True refs=63 missing_refs=0
POST/PUT without requestBody: []
Paths outside /api (кроме health): []
Missing frozen operationIds: []
Unexpected operationIds: []
Frozen contract problems: []
OpenAPI structural errors: []
OpenAPI contract checks passed
```

---

## 4. Проверки и результаты

| Проверка | Результат | Доказательство |
| --- | --- | --- |
| Pytest на PostgreSQL | 87 passed, покрытие `app` 99,37 %, порог `--cov-fail-under=60` | CI job `Тесты и покрытие (PostgreSQL)` |
| Alembic | `0001_initial_schema`; downgrade/upgrade и `alembic check` без расхождений | CI job `test`, локальные проверки |
| Контракт OpenAPI | 31 путь / 44 операции, 0 отсутствующих ссылок, `Frozen contract problems: []` | [validate_contract.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/api-tests/validate_contract.py), CI job `contract` |
| Живой smoke через Uvicorn | register → login → me → profile → form-data → exercises (поиск/фильтр/`Content-Range`) → карточка → 404 → password-reset/confirm → login новым паролем | локальный запуск на PostgreSQL |
| Docker smoke | compose build/up, `/health`, `/health/db`, 2909 упражнений, администратор | CI job `Сборка и smoke-проверка Docker` |
| CI backend | run [50047975586](https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/50047975586) на `master` = `9bbf594` — success | GitHub Actions |

---

## 5. Локальный запуск и проверка

```powershell
cd AI-Coach-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env   # DATABASE_URL, SECRET_KEY, SEED_*_PASSWORD
docker compose up -d db       # или локальный PostgreSQL 16+
python -m alembic upgrade head
python scripts/seed_db.py
python scripts/import_csv.py
uvicorn app.main:app --reload
python api-tests/validate_contract.py
python -m pytest -q --cov=app --cov-fail-under=60
```

Документация репозитория: [README backend](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/README.md), [docs/infra.md](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/docs/infra.md).

---

## 6. Облачное развёртывание (Render)

Backend и PostgreSQL развёрнуты в Render:
- сервис: [https://ai-coach-backend-8im3.onrender.com](https://ai-coach-backend-8im3.onrender.com);
- база данных: PostgreSQL в Render, подключение через `DATABASE_URL` (схема `postgresql+pg8000://`);
- при старте контейнера выполняются миграции Alembic, seed и импорт 2909 упражнений;
- в `CORS_ORIGINS` добавлен домен web на Vercel.

![Swagger UI backend на Render](lr7/screenshots/live-backend-docs.png)

*Рисунок 3. Развёрнутый на Render backend: Swagger UI `/docs`.*

| Проверка | Результат |
| --- | --- |
| `GET /health` | 200, `{"status":"ok","version":"1.0.0"}` |
| `GET /health/db` | 200, `{"status":"ok","database":"ok"}` |
| `GET /api/workouts/form-data` | 200, справочники мышц, инвентаря, ограничений, уровней и типов |
| `GET /api/exercises?skip=0&limit=1` | 200, `Content-Range: exercises 0-0/2909` |
| `GET /docs` | 200, Swagger UI |
| CORS с `Origin: https://ai-coach-web-tau.vercel.app` | 200, `Access-Control-Allow-Origin` и `Access-Control-Expose-Headers: Content-Range` присутствуют |

---

**Связанные страницы:** [[Лабораторная-7]] · [[API проекта (ЛР4)|API проекта]] · [[Логическая и физическая модель БД (ЛР4)|Логическая и физическая модель БД]] · [[Веб-приложение AI Coach]] · [[Мобильное приложение AI Coach]] · [[Инфраструктура и CI AI Coach]]
