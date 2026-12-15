# ЛР7 — журнал промптов и итоги Спринта 0 (роль A, backend)

**Дата:** 2026-12-15
**Репозитории:** `AI-Coach-backend` (`master`, ветка `lr7/backend-foundation`), `AI-Coach-mobile` (`master`).
**Область:** Спринт 0 по роли A — импорт датасета, ORM/Alembic, seed, заморозка OpenAPI, CI backend (и триггер CI mobile).

---

## 1. Исходный промпт (сокращённо)

Промпт нового чата роли A: прочитать `ПЛАН_РАБОТ.md`, SRS, API/UC, модель БД, план бэкенда, MCP-документ, текущий backend и методички ЛР7–ЛР9; выполнить Спринт 0:

- импорт 2909 упражнений из `data/Dataset_features.csv` с нормализацией `Equipment`;
- ORM-модели 14 таблиц, Alembic-миграции, config/DB session;
- seed администратора и тестового пользователя;
- исправить и заморозить OpenAPI (`workout_id`, `workout_item_id`, XAI, замена упражнения, rating 1–10 или −1, профиль/инвентарь/ограничения, маршруты `/api`, пароль ≥ 8);
- починить CI backend (ветка `master`, Sonar, тесты до сборки);
- после каждого куска — проверки и отчёт; вести журнал промптов ИИ.

Секреты, токены и реальные пароли в промпт/модель не передавались.

## 2. Что сгенерировано агентом и как проверено

| Блок | Что сделано | Файлы | Проверка |
| ---- | ----------- | ----- | -------- |
| Конфигурация и БД | `Settings` на `pydantic-settings`, bcrypt-хелперы, `Base`, engine/`SessionLocal`/`get_db`, CORS | `app/core/config.py`, `app/core/security.py`, `app/db/base.py`, `app/db/session.py`, `app/main.py` | `pytest`, импорт приложения, `/health/db` |
| ORM 14 таблиц | Все таблицы из `db/001_init.sql`: ограничения, индексы (включая GIN и частичный UNIQUE), связи M:N, JSONB | `app/models/models.py`, `app/models/__init__.py` | `test_core.py`, `alembic check` — «No new upgrade operations detected» |
| Alembic | Baseline `0001_initial_schema`, env читает `DATABASE_URL`/`settings`, downgrade/upgrade | `alembic.ini`, `alembic/env.py`, `alembic/versions/0001_initial_schema.py` | `test_migrations.py`: чистая схема → 14 таблиц; downgrade → base → upgrade; CLI на отдельной БД |
| Seed | Идемпотентный seed 12 единиц инвентаря, 3 ограничений, 12 слов сложности, профиля весов, администратора и тестового пользователя (профиль: Body Only/Dumbbell/Bands + Spine) | `scripts/seed_db.py` | `test_seed.py` (повторный запуск: все «exists/0»; bcrypt-проверка; короткий пароль отклоняется) |
| Импорт CSV | Валидация строк, нормализация `E-Z Curl Bar` → `EZ Curl Bar`, `Other` → `None`, 34 числовых признака в JSONB, upsert по `title`, флаги `--if-empty`, `--skip-invalid` | `scripts/import_csv.py` | `test_import_csv.py`: 2909 строк, 0 ошибок, `EZ Curl Bar`=22, `None`=254, повторный импорт — 0 вставок / 2909 обновлений |
| Заморозка OpenAPI | Новые/уточнённые схемы и маршруты, проверка замороженных правил в скрипте | `openapi/openapi.yaml`, `api-tests/validate_contract.py` | `validate_contract.py` (31 путь, 44 операции), `openapi-spec-validator` — OK |
| Health | `/health` (живость) и `/health/db` (SELECT 1, 503 при недоступности БД) | `app/api/health.py` | `test_health.py` (200 и 503 через override зависимости) |
| Docker | Образ копирует `alembic/`, `scripts/`, `data/`; entrypoint: миграции → seed → импорт → Uvicorn; compose без SQL-initdb | `Dockerfile`, `docker-compose.yml`, `scripts/docker_entrypoint.py`, `.env.example`, `render.yaml` | `docker compose config --quiet` — код 0; локально daemon недоступен, но job `docker` в CI собрал образ, поднял стек и проверил `/health`, `/health/db`, 2909 упражнений и администратора — **success** |
| CI backend | Триггер `master`+`main`; PostgreSQL-сервис; `alembic upgrade head`; pytest с `--cov-fail-under=60`; Sonar с проверкой токена и `qualitygate.wait`; Docker-smoke с проверкой 2909 упражнений и администратора | `.github/workflows/ci.yml` | Прогон на GitHub Actions: https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/49592912332 — **success** (contract, test, docker — success; шаг сканирования Sonar пропущен, т.к. `SONAR_TOKEN` не задан) |
| CI mobile | Триггер `master`, Sonar только при заданном токене | `AI-Coach-mobile/.github/workflows/ci.yml` | GitHub Actions run `49592913087` — **success**; коммит `7762543` |
| Документация | README и `docs/infra.md` актуализированы | `README.md`, `docs/infra.md` | сверка с командами и файлами |

## 3. Ручные исправления и итерации (критическая верификация)

1. **bcrypt вместо passlib.** В `requirements.txt` заменён `passlib[bcrypt]` на прямой `bcrypt>=4.0,<6.0`: установленная версия bcrypt 5.x конфликтует с passlib; хеширование и проверка реализованы напрямую в `app/core/security.py`, покрыто тестами.
2. **Именование CHECK-ограничений.** Соглашение `ck_%(table_name)s_%(constraint_name)s` удваивало префикс (`ck_feedback_ck_feedback_rating`); соглашение для `ck` убрано — имена совпадают с `db/001_init.sql` и миграцией.
3. **Alembic и переопределение URL.** `env.py` изначально всегда брал URL из `Settings`, из-за чего тест цикла downgrade/upgrade писал в основную тестовую БД. Теперь приоритет у явно заданного `sqlalchemy.url` (тесты), иначе — `Settings.database_url`; в `alembic.ini` URL пустой и добавлен `path_separator = os`.
4. **Валидация флагов безопасности при импорте.** Добавлена проверка `Knee_Load`/`Spine_Load`/`Overhead_Mvmt` ∈ {0, 1}; тест на «грязный» CSV это подтверждает.
5. **Индекс `ix_password_reset_user`.** Приведён к `(user_id, expires_at DESC)` в ORM, чтобы `alembic check` не находил расхождений с миграцией.
6. **Баг в тексте теста:** обращение к `sqltext` у `UniqueConstraint` исправлено фильтром `isinstance(c, CheckConstraint)`.

## 4. Проверки (фактические результаты)

- `pytest -q --cov=app --cov-report=term-missing --cov-fail-under=60` на временном PostgreSQL 17 (локально, порт 55432, отдельный кластер): **28 passed**, покрытие `app` — **100 %** (230 stmt; в объёме Спринта 0).
- `python api-tests/validate_contract.py`: `paths=31 operations=44 unique_operation_ids=True refs=63 missing_refs=0`, `Frozen contract problems: []`, `OpenAPI structural errors: []`, **passed**.
- `python -m alembic upgrade head` на чистой БД `ai_coach_cli` → 14 таблиц + `alembic_version`; `seed_db.py` → справочники + admin/user; `import_csv.py --if-empty` → 2909 добавлено, повторный запуск → «Импорт пропущен».
- `python -m alembic check` → «No new upgrade operations detected».
- `docker compose config --quiet` → код 0.
- **GitHub Actions (push `96215a7` в `master`):** run `49592912332` — **success**; jobs `Контракт OpenAPI`, `Тесты и покрытие (PostgreSQL)`, `SonarQube (quality gate)`, `Сборка и smoke-проверка Docker` — все `success`. В job `docker` образ собрался, стек поднялся, проверки `/health`, `/health/db`, `count(exercises)=2909` и роль администратора прошли. Шаг сканирования SonarQube `skipped`, потому что секрет `SONAR_TOKEN` не задан (job вывел warning).
- **CI mobile (push `7762543`):** run `49592913087` — **success**.
- **Не проверено:** реальный Sonar quality gate (нужны секреты `SONAR_TOKEN`, `SONAR_HOST_URL` в настройках репозитория). Локальный `docker build` не запускался (Docker daemon недоступен), но Docker-сборка подтверждена в CI.

## 5. Коммиты

**AI-Coach-backend** (`master`, merge `96215a7`):

- `e8c925a` — `LR7: add config, database session and SQLAlchemy models`
- `cd8358a` — `LR7: add alembic baseline, seed and dataset import`
- `0bb96b4` — `LR7: freeze OpenAPI contract and add DB health check`
- `e708df3` — `LR7: update Docker, CI and docs for migrations and dataset import`
- `96215a7` — `LR7: merge backend foundation sprint 0`

Ветка `lr7/backend-foundation` также запушена.

**AI-Coach-mobile** (`master`): `7762543` — `LR7: run mobile CI on master and gate Sonar scan by token`.

## 6. Заморозка контракта: что важно роли B

- Все прикладные маршруты — под `/api`; служебные — `/health` и `/health/db`.
- `POST /api/workouts/generate` → `{ workout_id, error, message, plan[], cooldown[], safety }`;
  элементы `plan[]`/`cooldown[]` — `WorkoutExercise`: `id` (id упражнения), `workout_item_id`,
  `title`, `desc`, `body_part`, `equipment`, `level`, `type`, `slot_type`, `xai`, `safety_verified`.
- `safety`: `{ applied_injuries[], blocked_flags[], excluded_count, safety_guarantee }`
  (блок «Учтено ваше ограничение» из макетов ЛР5).
- `POST /api/workouts/feedback`: `rating` — `oneOf` `[-1]` или `1..10` (0 запрещён), ответ
  `{ success, workout_item_id, rating, is_skipped, message }`.
- Новый `POST /api/workouts/items/{workoutItemId}/replace` (тело `{}` или
  `{ equipment?, injuries? }`): возвращает `{ workout_item_id, previous_exercise, exercise, message }`,
  обновляет упражнение в слоте, сбрасывает `is_skipped`, сохраняет новое `xai`, пишет `feedback.rating = -1`
  (перезаписывает прежнюю оценку элемента), при отсутствии альтернативы — `409`.
- `GET /api/users/me` и `PUT /api/users/me/profile` (частичное обновление `level`/`equipment`/`injuries`;
  `[]` очищает список, неизвестные названия → `400`); в `UserOut` добавлены обязательные
  `level`, `equipment`, `injuries`.
- `GET /api/workouts/form-data` → `muscles` (17 реальных значений `body_part` из датасета:
  `Abdominals`, `Lats`, `Lower Back`, `Middle Back` и т.д., без алиасов `Back`/`Core`),
  `equipment` (12 нормализованных названий), `injuries` (3 названия), `levels`, `types`.
- `POST /api/workouts/generate`: `equipment`/`injuries` можно не передавать или `null` — берутся из
  профиля; `[]` — «только Body Only» / «без ограничений».
- `GET /api/workouts/{id}`: `items[]` — `WorkoutItemDetails` (`workout_item_id`, `order`, `slot_type`,
  `is_skipped`, `rating` nullable, `xai`, `exercise`), у тренировки есть `safety`.
- История: `exercises[]` содержит `workout_item_id`, `exercise_id`, `title`, `rating` (nullable), `skipped`.
- Админка: добавлен CRUD `/api/admin/equipment` (`listEquipment`, `createEquipment`, `getEquipment`,
  `updateEquipment`, `deleteEquipment`); у `/api/admin/settings` добавлен `409`.
- Пароль: 8–128 символов (регистрация и сброс).

## 7. Решения и открытые вопросы (неблокирующие)

1. **Датасет:** фактически 2909 строк × **41 колонка** (34 признака в `features`), а не 45, как указано в плане; работаем с фактическим CSV.
2. **`Other` → `None`:** в справочнике `equipment` из ЛР4 нет `Other`, есть `None`; маппинг зафиксирован в импорте и тестах.
3. **Поведение replace:** считаем замену скипом старого упражнения (`feedback.rating = -1`), как в MCP-ядре и прототипе («Заменить (Скип)»). Если B нужно иное — сообщить до реализации Спринта 2.
4. **Docker:** локальный daemon не был запущен, но CI job `docker` (run `49592912332`) подтвердил сборку образа, старт стека, миграции, импорт 2909 упражнений и health-check.
5. **Sonar:** без секретов `SONAR_TOKEN`/`SONAR_HOST_URL` шаг сканирования пропускается с warning; для реального quality gate секреты нужно добавить в настройки репозитория.
6. **Следующий шаг A:** Спринт 1 — auth/JWT/me/password-reset, profile update, form-data и каталог упражнений с тестами.

---

# ЛР7 — журнал промптов и итоги Спринта 1 (роль A, backend + mobile)

**Дата:** 2026-12-15
**Репозитории:** `AI-Coach-backend` (`master` = `f1e48ed`), `AI-Coach-mobile` (`master` = `707099a`).
**Область:** Спринт 1 по роли A — аутентификация/JWT/профиль/сброс пароля, справочники и каталог упражнений, API/unit-тесты, mobile-фундамент, документация, проверка CI/деплоя.

## 2.1. Исходный промпт (сокращённо)

Промпт Спринта 1 роли A (`role-a-sprint1-prompt.md`) + отчёт роли B для A:
реализовать по замороженному контракту `POST /api/users/register`, `login`,
`GET /api/users/me`, `PUT /api/users/me/profile`, оба `password-reset`,
`get_current_user`/`require_admin`, in-process rate limiting на `/api/users/*`,
`GET /api/workouts/form-data`, `GET /api/exercises`, `GET /api/exercises/{id}`,
тесты API/юнитов с покрытием ≥ 60 %, контрактные проверки, ранний деплой/Render,
mobile-навигацию/API-клиент/хранение токена/вход-регистрацию/каркас экранов,
обновить CI/README/журнал. Секреты, токены и реальные пароли в промпт не
передавались.

## 2.2. Что сгенерировано агентом и как проверено

| Блок | Что сделано | Файлы | Проверка |
| ---- | ----------- | ----- | -------- |
| JWT и пароли | `create_access_token` (HS256, `sub=email`, exp из настроек), `decode_access_token`, `hash_user_password`/`verify_password` (bcrypt + `sha256$` для > 72 байт) | `app/core/security.py` | `tests/test_security_extra.py`, API-тесты логина/просроченного JWT |
| Зависимости авторизации | `get_current_user` (401 с текстом контракта при любом невалидном/отсутствующем токене), `require_admin` (403 `Доступ запрещён`) | `app/api/deps.py` | `tests/test_deps.py` (unit + HTTP-маршрут с ролью user/admin) |
| Rate limiting | `InMemoryRateLimiter` (скользящее окно, Lock), зависимость `rate_limit_users`, настройки `RATE_LIMIT_*` | `app/core/rate_limit.py`, `app/core/config.py` | `tests/test_auth.py::test_rate_limit_*`, `tests/test_security_extra.py` |
| Пользователи и профиль | `register_user`, `authenticate_user`, `update_user_profile` (частичное, `null` не меняет, `[]` очищает, неизвестные → 400), `request_password_reset`/`confirm_password_reset` (TTL 30 мин, sha256-хеш, одноразовость, гашение остальных токенов), `to_user_out` | `app/services/users.py`, `app/schemas/users.py`, `app/api/users.py` | `tests/test_auth.py` (22 теста), `tests/test_services.py` |
| Справочники и каталог | `get_form_data` (`muscles/types` из БД, `equipment/injuries` из таблиц), `search_exercises` (ILIKE с экранированием `% _ \`, точные фильтры, пагинация), `build_content_range`, карточка + 404 | `app/services/catalog.py`, `app/schemas/catalog.py`, `app/api/workouts.py`, `app/api/exercises.py` | `tests/test_catalog.py` (включая сквозной сценарий), `test_services.py` |
| Роутеры и контракт | Подключены роутеры, `operation_id` всех 11 реализованных операций (в т.ч. health) совпадают с `openapi.yaml`; `openapi.yaml` не менялся | `app/main.py`, `app/api/health.py`, `tests/test_contract_routes.py` | `validate_contract.py`, `openapi-spec-validator`, `tests/test_contract_routes.py` |
| Тесты | 59 новых тестов (всего 87, включая CORS-проверку `Content-Range`), включая e2e «register → login → me → profile → form-data → каталог → карточка → reset → confirm → login новым паролем» | `tests/test_auth.py`, `test_catalog.py`, `test_deps.py`, `test_security_extra.py`, `test_services.py`, `test_contract_routes.py`, `tests/conftest.py` | pytest на временном PostgreSQL 17 |
| Логирование/Alembic | `fileConfig(..., disable_existing_loggers=False)`; `logging.basicConfig` из `LOG_LEVEL` в `app/main.py` | `alembic/env.py`, `app/main.py` | Живой Uvicorn smoke: токен сброса появляется в логе; pytest caplog |
| Документация/деплой | README/docs/infra: эндпоинты, тексты `detail`, `Content-Range`, rate limit, примеры, инструкция Render; `render.yaml`: `APP_ENV=production`, `RATE_LIMIT_*`; `.env.example` | `README.md`, `docs/infra.md`, `render.yaml`, `.env.example` | сверка с кодом; `docker compose config` — код 0 |
| Mobile: API/хранение | Типизированный клиент по контракту (form-urlencoded login, Bearer, ошибки 400/401/422/сеть, `Content-Range`), `ApiError`, `expo-secure-store` + fallback, `AuthContext` (bootstrap через `/me`, 401 очищает токен) | `src/api/client.ts`, `src/api/index.ts`, `src/auth/*`, `src/storage/*` | Vitest + `tsc --noEmit` |
| Mobile: UI/навигация | Токены Style Guide (контраст, тач-цели 44/48, режим 55+), splash → auth → 4 вкладки; вход/регистрация с валидацией и восстановлением пароля, каталог (поиск 300 мс, фильтры, «Показать ещё», карточка), профиль (уровень/инвентарь/ограничения/выход), каркасы генератора/истории | `App.tsx`, `src/navigation/AppNavigator.tsx`, `src/screens/*`, `src/components/*`, `src/theme/*`, `src/hooks/*`, `src/utils/*` | `npm test` (24), `npm run typecheck`, `npx expo export --platform android` |
| Mobile CI/документация | CI: `npm test` перед typecheck; README/docs/infra; `.env.example` (адреса эмулятора/устройства) | `.github/workflows/ci.yml`, `README.md`, `docs/infra.md`, `.env.example`, `app.json`, `package.json` | GitHub Actions run `49614787003` — success |

## 2.3. Ручные исправления и итерации (критическая верификация)

1. **Alembic отключал логгеры приложения.** В `alembic/env.py` `fileConfig(config.config_file_name)` по умолчанию имеет `disable_existing_loggers=True`; если `app.services.users` импортирован до миграций (в тестах при сборе нескольких файлов), логгер отключался и `caplog` не видел токен сброса. Исправлено на `disable_existing_loggers=False`; тест с `caplog` снова стабилен.
2. **INFO-лог токена не выходил в Uvicorn.** Живой smoke через Uvicorn показал, что без настройки root-логгера сообщение `app.services.users` уровня INFO не появлялось в stderr (root level WARNING). Добавлен `logging.basicConfig(level=LOG_LEVEL)` в `app/main.py`; smoke прошёл, токен читается из лога. При `APP_ENV=production`/`prod` токен не логируется.
3. **operationId health-маршрутов.** Новый тест `test_contract_routes.py` выявил, что `/health` и `/health/db` в рантайме имели автогенерированные `operationId`; добавлены `healthCheck`/`healthCheckDb` в `app/api/health.py`.
4. **FastAPI 0.162 и `app.routes`.** В установленной версии `include_router` создаёт ленивые `_IncludedRouter`, поэтому контрактный тест переведён на `app.openapi()["paths"]` (сравнение путей, методов, `operationId` и успешных статусов с `openapi.yaml`).
5. **Тест `Content-Range` в живом smoke.** Первая версия smoke-скрипта ожидала общий `/2909` при фильтрованном запросе; исправлено на проверку формата `exercises 0-4/{total}` и `total > 0`.
6. **Длинные пароли и bcrypt.** Сохранено поведение `hash_password` (ValueError > 72 байт, существующий тест зелёный), для пользовательских паролей добавлен `hash_user_password` с SHA-256-префиксом для > 72 байт; пароль до 128 символов работает, хвост после 72 байт проверяется.
7. **Mobile TS strict.** Исправлены типы дефолтного `fetchImpl`, убрана недостижимая ветка в `formatApiError`, тест импортирует `tokenStorage` из `src/auth`, ожидания кодирования query/формы приведены к `encodeURIComponent`, fallback `secureStorage.getItem` теперь читает память, если SecureStore вернул `null` после ошибки записи.
8. **Гонка `Показать ещё` в каталоге.** При смене фильтров во время загрузки следующей страницы сбрасывается `loadingMore`; переключатель мышц в генераторе без побочных эффектов внутри state-updater.

## 2.4. Проверки (фактические результаты)

- **pytest backend (временный PostgreSQL 17, порт 55432):** `87 passed`, покрытие `app` **99,37 %** (630 stmt, 4 miss).
- **Контракт:** `validate_contract.py` — `paths=31 operations=44`, `Frozen contract problems: []`, `OpenAPI contract checks passed`; `openapi-spec-validator` — OK.
- **Alembic:** `alembic upgrade head` на чистой `ai_coach_cli`, `alembic check` — «No new upgrade operations detected».
- **Живой Uvicorn smoke** на отдельной БД `ai_coach_cli` (порт 8001): регистрация → вход → me → профиль → form-data → каталог (поиск/фильтр/`Content-Range`) → карточка → 404 → password-reset (токен из серверного лога) → confirm → старый пароль 401 → новый пароль 200 — **OK**.
- **GitHub Actions backend:** run [`49615890131`](https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/49615890131) (push `f1e48ed` в `master`) — **success**; jobs: контракт, тесты (PostgreSQL), SonarQube (скан **skipped** без секретов), Docker smoke (сборка образа, стек, проверки 2909 упражнений и администратора) — success.
- **Mobile:** `npm test` — **24 passed**; `npm run typecheck` — 0 ошибок; `npx expo export --platform android` — успешно (644 модуля, Hermes-бандл 1.6 MB).
- **GitHub Actions mobile:** run [`49614787003`](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/49614787003) (push `707099a` в `master`) — **success** (tests + typecheck; Sonar skipped без секретов).
- **Docker:** `docker compose config --quiet` — код 0; локальный daemon недоступен, сборка подтверждена CI job `docker`.
- **Не проверено:** реальный Sonar quality gate (нет секретов), облачный деплой Render (нет аккаунта/секретов), запуск mobile на устройстве/эмуляторе, локальная сборка Docker-образа.

## 2.5. Коммиты

**AI-Coach-backend (`master` = `f1e48ed`):**

- `be26db6` — `LR7: implement auth, JWT, profile and password reset` (`lr7/backend-auth`)
- `298dbc2` — `LR7: implement form-data and exercises catalog endpoints` (`lr7/backend-catalog`)
- `0a8f2d9` — `LR7: document sprint 1 API and configure Render production env`
- `416d7f6` — `LR7: configure app logging so local reset tokens reach server log`
- `f724ee6` — `LR7: add CORS Content-Range test and refine sprint 1 docs` (`lr7/backend-sprint1-polish`)
- `dac4e5b` — `LR7: merge backend auth and profile sprint 1`
- `15fc208` — `LR7: merge backend catalog and docs sprint 1`
- `f1e48ed` — `LR7: merge backend sprint 1 polish`

**AI-Coach-mobile (`master` = `707099a`):**

- `9f13bfa` — `LR7: implement mobile auth, API client, catalog and profile foundation` (`lr7/mobile-foundation`)
- `707099a` — `LR7: merge mobile foundation sprint 1`

## 2.6. Решения и открытые вопросы Спринта 1

1. **Сброс пароля:** доставка писем не входит в объём ЛР7; в local/dev сырой токен пишется в лог сервера (`app.services.users`) и не возвращается в HTTP-ответе; при `APP_ENV=production` токен не логируется. В БД — только SHA-256-хеш, TTL 30 мин, одноразовость; при успехе гасятся остальные активные токены пользователя.
2. **`Content-Range`:** непустая страница — `exercises {skip}-{skip+count-1}/{total}`, пустая — `exercises */{total}`; число после `/` всегда общее количество.
3. **Тексты `detail`:** зафиксированы в `role-a-sprint1-report.md` (совпадают с ожиданиями B из `lr7/questions.md`).
4. **Rate limiter:** in-process, ключ IP+путь, по умолчанию 20 запросов / 60 с; настраивается `RATE_LIMIT_*`; в multi-worker счётчики независимы (Redis не используется).
5. **Пароли > 72 байт:** bcrypt от SHA-256-дайджеста с префиксом `sha256$`; обычные пароли и seed — стандартный bcrypt.
6. **Контракт:** `openapi/openapi.yaml` в Спринте 1 не изменялся; новых полей/маршрутов нет.
7. **Render:** реальный деплой не выполнялся — нужны аккаунт Render и секреты; пошаговая инструкция в README/docs/infra. `render.yaml` дополнен `APP_ENV=production` и `RATE_LIMIT_*`.
8. **Sonar:** quality gate по-прежнему не подтверждён (нет `SONAR_TOKEN`/`SONAR_HOST_URL`); в CI шаг сканирования пропущен с warning.
9. **Mobile:** запуск на устройстве/эмуляторе не проверен; навигация реализована на состоянии React без дополнительных нативных зависимостей; добавлен только `expo-secure-store` (SDK 58) и devDependency `vitest`.
10. **Следующий шаг A:** Спринт 2 — генерация/TemplateEngine/k-NN/SafetyFilter/XAI, feedback/replace, история/статистика, админка, MCP на PostgreSQL, доработка mobile.
