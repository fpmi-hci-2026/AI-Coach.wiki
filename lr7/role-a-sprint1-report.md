# ЛР7, Спринт 1 — отчёт роли A для роли B (backend / mobile / API)

**Дата:** 2026-12-15
**От кого:** роль A (backend, mobile, контракт API, CI backend/mobile)
**Подробный журнал промптов и проверок:** [`backend-prompt-journal.md`](backend-prompt-journal.md)
**Предыдущий отчёт (Спринт 0):** [`role-a-handoff.md`](role-a-handoff.md)

---

## 1. Главное коротко

1. **Backend Спринта 1 реализован по замороженному контракту** без изменений
   `openapi/openapi.yaml` (31 путь / 44 операции). Работают: регистрация,
   вход (JWT HS256, 7 дней), `me`, обновление профиля, запрос и подтверждение
   сброса пароля, `form-data`, каталог упражнений с поиском/фильтрами/
   пагинацией/`Content-Range` и карточка упражнения.
2. **Backend `master` = `f1e48ed`** (merge `lr7/backend-auth`,
   `lr7/backend-catalog` и `lr7/backend-sprint1-polish`). CI run
   [`49615890131`](https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/49615890131)
   — **success**: contract, test (PostgreSQL), Docker smoke (сборка образа,
   стек, 2909 упражнений, администратор). Шаг SonarQube **skipped** (нет
   секретов `SONAR_TOKEN`/`SONAR_HOST_URL`) — quality gate не подтверждён.
3. **Mobile Спринта 1 реализован**: навигация, API-клиент по контракту,
   безопасное хранение JWT (`expo-secure-store`), вход/регистрация с
   валидацией, каталог с поиском/фильтрами/пагинацией/карточкой, профиль,
   каркас генератора/истории, дизайн-токены и режим 55+.
   `master` = `707099a` (merge `lr7/mobile-foundation`), CI run
   [`49614787003`](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/49614787003)
   — **success** (тесты + typecheck; Sonar skipped).
4. **Локальные проверки backend:** 87 pytest passed, покрытие `app` 99,37 %;
   `validate_contract.py` и `openapi-spec-validator` — OK; `alembic check` —
   без расхождений; живой smoke через Uvicorn на временном PostgreSQL 17
   (порт 55432) прошёл сквозной сценарий.
5. **Локальные проверки mobile:** `npm test` — 24 passed, `npm run typecheck` —
   0 ошибок, `npx expo export --platform android` — бандл собран. На реальном
   устройстве/эмуляторе **не запускалось** (в окружении нет эмулятора/Expo Go).
6. **Облачный деплой на Render не выполнялся:** нужны аккаунт Render,
   PostgreSQL и секреты пользователя. `render.yaml` подготовлен
   (`APP_ENV=production`, `RATE_LIMIT_*`, healthcheck `/health`), инструкция —
   в `AI-Coach-backend/README.md` и `docs/infra.md`.

---

## 2. Что реально работает в API (Спринт 1)

Базовый URL локально: `http://localhost:8000`. CORS уже отдаёт
`Content-Range`. Все ошибки — `{ "detail": ... }`.

| Метод и путь | Доступ | Поведение |
| --- | --- | --- |
| `POST /api/users/register` | публичный | JSON `{name, email, password}` → `201 UserOut`; email приводится к lower-case, роль `user`, bcrypt-хеш, `level: null`, `equipment: []`, `injuries: []` |
| `POST /api/users/login` | публичный | `application/x-www-form-urlencoded` `username=<email>&password=<...>` → `200 {access_token, token_type: "bearer"}`; JWT HS256 `sub=email`, срок 7 дней (`ACCESS_TOKEN_EXPIRE_MINUTES=10080`) |
| `GET /api/users/me` | Bearer | `200 UserOut` с `level`, `equipment[]`, `injuries[]`; `password_hash` не отдаётся |
| `PUT /api/users/me/profile` | Bearer | Частичное обновление `level`/`equipment`/`injuries`; не переданное или `null` поле не меняется; `[]` очищает; изменения сразу видны в `/me` и применяются к генерации (Спринт 2) без перезапуска |
| `POST /api/users/password-reset` | публичный | Всегда `202 {detail: "Если аккаунт существует, письмо отправлено"}` (существование аккаунта не раскрывается); для существующего email создаёт одноразовый токен TTL 30 мин, в БД только SHA-256-хеш; в local/dev сырой токен пишется в лог сервера, в HTTP-ответе его нет; при `APP_ENV=production` в лог не пишется |
| `POST /api/users/password-reset/confirm` | публичный | JSON `{token, new_password}` → `200 {detail: "Пароль обновлён"}`; токен одноразовый, проверяются срок и `used_at`; при успехе остальные активные токены пользователя тоже гасятся |
| `GET /api/workouts/form-data` | публичный | `muscles` (17 отсортированных значений `exercises.body_part`), `equipment` (12 нормализованных названий), `injuries` (3 названия), `levels` = `[Beginner, Intermediate, Expert]`, `types` (7 отсортированных значений `exercises.type`) |
| `GET /api/exercises` | публичный | `q` — подстрока `title` без учёта регистра (до 100 символов, `%`/`_` экранируются); точные фильтры `body_part`, `equipment`, `level` (enum → иначе 422), `type`; `skip` ≥ 0, `limit` 1..100 (по умолчанию 50); заголовок `Content-Range` |
| `GET /api/exercises/{exerciseId}` | публичный | `200 Exercise` или `404 {detail: "Ресурс не найден"}`; `id ≤ 0`/не число → 422 |
| `GET /health`, `GET /health/db` | публичный | Без изменений; `operationId` приведены к `healthCheck`/`healthCheckDb` |

### Точные тексты `detail`

- дубликат email при регистрации (`400`): `Пользователь с таким email уже существует`;
- неверный вход (`401`): `Неверный email или пароль`;
- отсутствующий/битый/просроченный JWT или токен удалённого пользователя (`401`):
  `Не удалось проверить учетные данные (Токен недействителен)`;
- не-admin на маршруте с `require_admin` (`403`): `Доступ запрещён`
  (сам `require_admin` готов и покрыт тестами; admin-маршруты — Спринт 2);
- несуществующее упражнение (`404`): `Ресурс не найден`;
- неизвестный инвентарь (`400`): `Неизвестные значения инвентаря: <список>`;
- неизвестное ограничение (`400`): `Неизвестные значения ограничений: <список>`;
- неверный/просроченный/использованный reset-токен (`400`):
  `Недействительный или просроченный токен`;
- превышение лимита запросов (`429`): `Слишком много запросов. Повторите позже.`
  (+ заголовок `Retry-After`);
- успешный сброс пароля (`200`): `Пароль обновлён`;
- запрос сброса пароля (`202`): `Если аккаунт существует, письмо отправлено`;
- пустая таблица упражнений на `form-data` (`500`): `База пуста`;
- ошибки валидации Pydantic/FastAPI (`422`): стандартный массив `detail[]`
  с `loc`/`msg`/`type` — как уже обрабатывает web.

### `Content-Range` каталога

- Есть результаты: `exercises {skip}-{skip+len(items)-1}/{total}`,
  например `exercises 0-49/2909` или `exercises 10-14/2909`.
- Пустая страница (ничего не найдено или `skip` за пределами выборки):
  `exercises */{total}` (`exercises */0` или `exercises */2909`).
  Число после последнего `/` всегда общее количество — парсер web
  продолжает работать.

### Ограничение частоты (429)

Простой in-process лимитер (без Redis) на все маршруты `/api/users/*`:
скользящее окно, ключ — IP клиента + путь запроса. По умолчанию
`RATE_LIMIT_MAX_REQUESTS=20`, `RATE_LIMIT_WINDOW_SECONDS=60`,
`RATE_LIMIT_ENABLED=true`. Превышение → `429` с `detail` выше. При запуске
нескольких воркеров счётчики независимы (для ЛР7/ЛР8 допустимо; Redis не
используется).

### Пароль 8–128 и bcrypt

- Валидация Pydantic: `min_length=8`, `max_length=128` (символов).
- Для паролей длиннее 72 байт UTF-8 используется bcrypt от SHA-256-дайджеста
  с префиксом хеша `sha256$`, чтобы не терять символы после 72-го байта.
  Обычные пароли и seed-пользователи — стандартный bcrypt (`$2b$...`);
  `verify_password` понимает оба формата.

### Примеры запросов/ответов

```powershell
# Регистрация
curl.exe -X POST http://localhost:8000/api/users/register ^
  -H "Content-Type: application/json" ^
  -d "{\"name\":\"Анна\",\"email\":\"anna@example.com\",\"password\":\"Password123!\"}"
# 201:
# {"id":1,"name":"Анна","email":"anna@example.com","role":"user","level":null,"equipment":[],"injuries":[]}

# Вход
curl.exe -X POST http://localhost:8000/api/users/login ^
  -H "Content-Type: application/x-www-form-urlencoded" ^
  -d "username=anna@example.com&password=Password123!"
# 200: {"access_token":"<JWT>","token_type":"bearer"}

# Профиль
curl.exe http://localhost:8000/api/users/me -H "Authorization: Bearer <JWT>"

# Обновление профиля
curl.exe -X PUT http://localhost:8000/api/users/me/profile ^
  -H "Authorization: Bearer <JWT>" -H "Content-Type: application/json" ^
  -d "{\"level\":\"Beginner\",\"equipment\":[\"Body Only\",\"Dumbbell\"],\"injuries\":[\"Spine (Позвоночник)\"]}"
# 200: UserOut с level/equipment/injuries

# Сброс пароля (в локальном логе backend строка «Токен сброса пароля ...: <token>»)
curl.exe -X POST http://localhost:8000/api/users/password-reset ^
  -H "Content-Type: application/json" -d "{\"email\":\"anna@example.com\"}"
# 202: {"detail":"Если аккаунт существует, письмо отправлено"}

curl.exe -X POST http://localhost:8000/api/users/password-reset/confirm ^
  -H "Content-Type: application/json" ^
  -d "{\"token\":\"<token>\",\"new_password\":\"NewPassword123!\"}"
# 200: {"detail":"Пароль обновлён"}

# Справочники и каталог
curl.exe http://localhost:8000/api/workouts/form-data
curl.exe "http://localhost:8000/api/exercises?q=press&body_part=Chest&equipment=Body%20Only&level=Beginner&skip=0&limit=10"
# 200: массив Exercise + Content-Range: exercises 0-4/52 (пример)
curl.exe http://localhost:8000/api/exercises/1
```

**Важно для web:** имена/типы полей ответов не менялись. `UserOut.equipment`
и `injuries` возвращаются отсортированными по `id` справочника (для seed —
`["Body Only", "Dumbbell", "Bands"]` и `["Spine (Позвоночник)"]`). Email
хранится и сравнивается в нижнем регистре. Контракт `openapi.yaml` не
правился.

---

## 3. Как запустить и проверить локально

```powershell
cd "D:\Code\BSU\P4MI\Lab1\AI-Coach-backend"
Copy-Item .env.example .env   # DATABASE_URL, SECRET_KEY, SEED_*_PASSWORD
# PostgreSQL (docker compose up -d db или свой сервер; не трогайте чужую БД)
.\.venv\Scripts\Activate.ps1
python -m alembic upgrade head
python scripts/seed_db.py
python scripts/import_csv.py
uvicorn app.main:app --reload
```

Тесты backend на отдельной БД (схема пересоздаётся тестами):

```powershell
$env:TEST_DATABASE_URL = "postgresql+pg8000://ai_coach:<password>@localhost:5432/ai_coach_test"
python -m pytest -q --cov=app --cov-fail-under=60
python api-tests/validate_contract.py
```

Mobile:

```powershell
cd "D:\Code\BSU\P4MI\Lab1\AI-Coach-mobile"
npm ci            # или npm install
npm test          # Vitest: 24 tests
npm run typecheck
$env:EXPO_PUBLIC_API_URL = "http://localhost:8000" # Android-эмулятор: http://10.0.2.2:8000
npm start
```

---

## 4. Коммиты и артефакты

**AI-Coach-backend** (`master` = `f1e48ed`):

- `be26db6` — `LR7: implement auth, JWT, profile and password reset` (ветка `lr7/backend-auth`)
- `298dbc2` — `LR7: implement form-data and exercises catalog endpoints` (ветка `lr7/backend-catalog`)
- `0a8f2d9` — `LR7: document sprint 1 API and configure Render production env`
- `416d7f6` — `LR7: configure app logging so local reset tokens reach server log`
- `f724ee6` — `LR7: add CORS Content-Range test and refine sprint 1 docs` (ветка `lr7/backend-sprint1-polish`)
- `dac4e5b` — merge `lr7/backend-auth`; `15fc208` — merge `lr7/backend-catalog`; `f1e48ed` — merge `lr7/backend-sprint1-polish`

**AI-Coach-mobile** (`master` = `707099a`):

- `9f13bfa` — `LR7: implement mobile auth, API client, catalog and profile foundation` (ветка `lr7/mobile-foundation`)
- `707099a` — `LR7: merge mobile foundation sprint 1`

**Главные файлы backend:** `app/api/users.py`, `app/api/deps.py`,
`app/api/workouts.py`, `app/api/exercises.py`, `app/core/security.py`,
`app/core/rate_limit.py`, `app/schemas/`, `app/services/users.py`,
`app/services/catalog.py`, `tests/test_auth.py`, `tests/test_catalog.py`,
`tests/test_deps.py`, `tests/test_security_extra.py`, `tests/test_services.py`,
`tests/test_contract_routes.py`, `alembic/env.py` (исправлен
`fileConfig(..., disable_existing_loggers=False)`), `app/main.py` (логирование
из `LOG_LEVEL`), `render.yaml`, `.env.example`, `README.md`, `docs/infra.md`.

**Главные файлы mobile:** `App.tsx`, `src/api/client.ts`, `src/api/index.ts`,
`src/auth/AuthContext.tsx`, `src/auth/tokenStorage.ts`,
`src/storage/secureStorage.ts`, `src/theme/tokens.ts`,
`src/theme/ThemeContext.tsx`, `src/navigation/AppNavigator.tsx`,
`src/screens/*`, `src/components/*`, `src/hooks/useFormData.ts`,
`src/utils/*`, `*.test.ts`, `vitest.config.mts`, `.github/workflows/ci.yml`.

---

## 5. Проверки (фактические результаты)

| Проверка | Результат |
| --- | --- |
| `pytest -q --cov=app --cov-fail-under=60` (временный PostgreSQL 17, порт 55432) | **87 passed**, покрытие `app` **99,37 %** (630 stmt, 4 miss: ветка `IntegrityError` при гонке регистрации и `user is None` в confirm) |
| `python api-tests/validate_contract.py` | `paths=31 operations=44 unique_operation_ids=True refs=63 missing_refs=0`, problems `[]`, **passed** |
| `python -m openapi_spec_validator openapi/openapi.yaml` | **OK** |
| `python -m alembic check` | **No new upgrade operations detected** (новых таблиц/миграций не требовалось) |
| Живой Uvicorn smoke (порт 8001, отдельная БД `ai_coach_cli`) | **OK**: register → login → me → profile → form-data → exercises (search/filter/`Content-Range`) → exercise card → 404 → password-reset (токен из лога) → confirm → login новым паролем |
| `docker compose config --quiet` | код 0; локальный Docker daemon недоступен, сборка образа/стек подтверждены job `docker` в CI (**success**) |
| GitHub Actions backend run `49615890131` (push `f1e48ed`) | **success**: contract, test, sonar job success (скан **skipped** без секретов), docker success |
| Mobile: `npm test` | **24 passed** (4 файла) |
| Mobile: `npm run typecheck` | **0 ошибок** |
| Mobile: `npx expo export --platform android` | **успешно** (644 модуля, Hermes-бандл 1.6 MB) |
| GitHub Actions mobile run `49614787003` (push `707099a`) | **success**: tests + typecheck; sonar job success (скан **skipped** без секретов) |

**Не проверено / честно:**

- Sonar quality gate реально не прогонялся (нет секретов `SONAR_TOKEN`/`SONAR_HOST_URL`).
- Облачный деплой Render не выполнялся (нет аккаунта/секретов пользователя).
- Mobile не запускался на реальном устройстве/эмуляторе; проверены тесты,
  typecheck и сборка Metro-бандла.
- Docker-образ локально не собирался (daemon недоступен), но job `docker`
  в CI собрал образ и поднял стек.

---

## 6. Вопросы/блокеры и что дальше

**Требует действий пользователя:**

1. **Render:** создать Blueprint из `render.yaml`, PostgreSQL, задать
   `DATABASE_URL` (в формате `postgresql+pg8000://...`), `SEED_*_EMAIL`,
   `SEED_*_PASSWORD`, `CORS_ORIGINS` (включая домен web после его деплоя).
   После деплоя прислать B публичный URL API для `NEXT_PUBLIC_API_URL` и
   добавить домен web в `CORS_ORIGINS`.
2. **Секреты SonarQube** в GitHub (`AI-Coach-backend`, `AI-Coach-mobile`,
   `AI-Coach-web`) — после добавления quality gate станет реальным блокером;
   до этого честно писать «Sonar пропущен».
3. **Push `AI-Coach-web`** (HTTP 403 у роли B) — не зона A, но без него
   облачный CI web/Sonar не запускались.

**Для роли B (Спринт 2/3):**

- Для E2E/API-тестов backend можно поднимать локально или через CI-образ;
  учётные записи создавайте через `POST /api/users/register` или seed из
  `.env`/secrets (пароли в чат/коммиты не передавать).
- Для повторного `DELETE` в админке (Спринт 2) предлагаю `404` при
  отсутствующем id — зафиксирую при реализации админки; до этого не блокирует.
- Список и поведение остальных маршрутов (`/api/workouts/*`, `/api/admin/*`)
  не менялись — Спринт 2 по плану.
- `Content-Range` на списках: формат `{resource} {start}-{end}/{total}` или
  `*/{total}` для пустой страницы; число после `/` всегда `total`.

**Неблокирующие решения, зафиксированные в журнале:**

- Доставка писем для сброса пароля не входит в объём ЛР7: в local/dev токен
  логируется backend (`app.services.users`), в production (`APP_ENV=production`)
  не логируется и в HTTP-ответе никогда не возвращается.
- Rate limiter in-process (без Redis) с настройками `RATE_LIMIT_*`.
- Пароли 73–128 байт поддерживаются через bcrypt от SHA-256 (`sha256$`-хеш).
