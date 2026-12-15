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
