# ЛР7, Спринт 0 — отчёт роли A для роли B (backend / mobile / API)

> **Актуальный отчёт по Спринту 1:** [`role-a-sprint1-report.md`](role-a-sprint1-report.md) (backend `f1e48ed`, mobile `707099a`).

**Дата:** 2026-12-15
**От кого:** роль A (backend, mobile, контракт API, CI backend/mobile)
**Подробный журнал промптов и проверок:** [`backend-prompt-journal.md`](backend-prompt-journal.md)
**Промпт следующего шага роли A:** [`role-a-sprint1-prompt.md`](role-a-sprint1-prompt.md)

---

## 1. Что запушено и что нужно подтянуть

| Репозиторий | Ветка | Коммит | Что внутри |
| ----------- | ----- | ------ | ---------- |
| `AI-Coach-backend` | `master` | `96215a7` (merge `lr7/backend-foundation`) | config, SQLAlchemy, 14 ORM-моделей, Alembic baseline, seed, импорт 2909 упражнений, `/health` + `/health/db`, замороженный OpenAPI, CI, Docker |
| `AI-Coach-mobile` | `master` | `7762543` | только исправление CI (триггер `master`, Sonar по токену); экраны — Спринт 1 |
| `AI-Coach.wiki` | `master` | см. `git log` | `lr7/backend-prompt-journal.md`, этот отчёт, промпт Спринта 1 |

`AI-Coach-web/**` и `AI-Coach/README.md` роль A не редактировала. Перед работой сделай `git pull` во всех репозиториях.

## 2. Что реально сделано и проверено (Спринт 0)

| Блок | Результат | Проверка |
| ---- | --------- | -------- |
| Датасет | `scripts/import_csv.py`: 2909 упражнений, 34 числовых признака в JSONB, upsert по `title`, `--if-empty`, `--skip-invalid` | 2909 строк, 0 ошибок; повторный импорт — 0 вставок / 2909 обновлений; `EZ Curl Bar` = 22, `None` = 254 |
| Seed | `scripts/seed_db.py`: 12 единиц инвентаря, 3 ограничения, 12 слов сложности, профиль весов, admin + тестовый пользователь | тесты идемпотентности, bcrypt-проверка; пароли только из env, в git не хранятся |
| БД | 14 ORM-моделей, Alembic `0001_initial_schema`, downgrade/upgrade | `pytest` на PostgreSQL, `alembic check` — расхождений нет |
| API | `/health`, `/health/db`; контракт OpenAPI заморожен (31 путь, 44 операции) | `validate_contract.py` + `openapi-spec-validator` — OK; 28 тестов, покрытие `app` 100 % (в объёме Спринта 0) |
| CI backend | `contract` → `test` (PostgreSQL, покрытие ≥60 %) → `sonar` → `docker` | GitHub Actions run [`49592912332`](https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/49592912332) — **success**; job `docker` собрал образ, поднял стек, проверил `/health`, `/health/db`, 2909 упражнений и администратора |
| CI mobile | Триггер `master`, Sonar только при токене | GitHub Actions run `49592913087` — **success** |

**Важно про Sonar:** секреты `SONAR_TOKEN` и `SONAR_HOST_URL` в GitHub пока не заданы, поэтому шаг сканирования SonarQube пропускается с warning. Quality gate реально не прогонялся — не считать подтверждённым до добавления секретов и зелёного прогона. Секреты нужны в настройках всех трёх репозиториев (`AI-Coach-backend`, `AI-Coach-mobile`, `AI-Coach-web`).

## 3. Замороженный контракт API: что изменилось для web

Полная спецификация — `AI-Coach-backend/openapi/openapi.yaml` (читать её как источник истины; web-клиент B уже синхронизирован с ней).

- Все прикладные маршруты — под `/api`; вне `/api` только служебные `GET /health` и `GET /health/db`.
- **`UserOut`** теперь обязательно содержит `level`, `equipment[]`, `injuries[]` (названия из справочников).
- **`PUT /api/users/me/profile`** (`updateProfile`): частичное обновление `level` / `equipment` / `injuries`. Поле не передано или `null` — не меняется; `[]` — очищает список; неизвестное название → `400`. Возвращает обновлённый `UserOut`.
- **`FormData`** (`GET /api/workouts/form-data`) содержит обязательные `muscles`, `equipment`, `injuries`, `levels`, `types`. `muscles` — 17 реальных значений `body_part` из датасета, **без алиасов `Back`/`Core`**: `Abdominals, Abductors, Adductors, Biceps, Calves, Chest, Forearms, Glutes, Hamstrings, Lats, Lower Back, Middle Back, Neck, Quadriceps, Shoulders, Traps, Triceps`. `equipment` — 12 нормализованных названий: `Body Only, Dumbbell, Barbell, EZ Curl Bar, Cable, Machine, Kettlebells, Bands, Medicine Ball, Exercise Ball, Foam Roll, None`. `injuries` — `Knee (Колени)`, `Spine (Позвоночник)`, `Shoulder (Плечи)`. `types` — 7 значений из датасета.
- **`POST /api/workouts/generate`**:
  - запрос: `equipment` и `injuries` можно не передавать или `null` — берутся из профиля пользователя; явный `[]` означает «только собственный вес (Body Only)» / «без ограничений»;
  - ответ: `workout_id`, `error`, `message`, `plan[]`, `cooldown[]`, `safety`;
  - элементы `plan[]`/`cooldown[]` — `WorkoutExercise`: `id` (id упражнения), `workout_item_id`, `title`, `desc`, `body_part`, `equipment`, `level`, `type`, `slot_type`, `xai`, `safety_verified`;
  - `safety` — `{ applied_injuries[], blocked_flags[], excluded_count, safety_guarantee }` (данные для блока «Учтено ваше ограничение»).
- **`POST /api/workouts/feedback`**: `rating` — `oneOf` `[-1]` или целое `1..10`, значение `0` запрещено; добавлено необязательное `comment`; ответ `{ success, workout_item_id, rating, is_skipped, message }`.
- **Новый `POST /api/workouts/items/{workoutItemId}/replace`** (`replaceWorkoutItem`): тело необязательное `{}` или `{ equipment?, injuries? }`; возвращает `{ workout_item_id, previous_exercise, exercise, message }`. Поведение: подбирает безопасный аналог для той же мышцы/слота, обновляет упражнение в слоте, сбрасывает `is_skipped = false`, сохраняет новое `xai`, пишет `feedback.rating = -1` (перезаписывает прежнюю оценку элемента); нет альтернативы → `409`.
- **`GET /api/workouts/{workoutId}`**: `items[]` — `WorkoutItemDetails` (`workout_item_id`, `order`, `slot_type`, `is_skipped`, `rating` nullable, `xai`, `exercise`; поле `id` заменено на `workout_item_id`), у тренировки есть `safety`.
- **История** (`GET /api/workouts/history`): в `exercises[]` добавлены `workout_item_id`, `exercise_id`, `rating` (nullable), `title`, `skipped`.
- **Админка:** добавлен CRUD `/api/admin/equipment` (`listEquipment`, `createEquipment`, `getEquipment`, `updateEquipment`, `deleteEquipment`); у `/api/admin/settings` добавлен ответ `409`.
- Пароль: 8–128 символов (регистрация и подтверждение сброса).

### Соответствие прототипам ЛР5

- «Почему рекомендовано?» — поле `xai` у элемента плана; «Безопасно ✓» — `safety_verified: true`; блок «Учтено ваше ограничение» — `safety`.
- «Заменить (Скип)» — `POST /api/workouts/feedback` с `rating: -1` (пометка пропуска) или `POST /api/workouts/items/{workoutItemId}/replace` (подбор и замена аналога).
- Русские подписи прототипа к значениям API: `Вес тела` → `Body Only`, `Гантели` → `Dumbbell`, `Штанга` → `Barbell`, `Резин. ленты` → `Bands`, `Без инвентаря` → `None`; `Пресс` → `Abdominals`, `Грудь` → `Chest`, `Спина` → `Lats`/`Lower Back`/`Middle Back`, `Ноги` → `Quadriceps`/`Glutes`/`Hamstrings`/`Calves`, `Плечи` → `Shoulders`, `Руки` → `Biceps`/`Triceps`/`Forearms`.

### Текущая готовность backend

Реализованы **только** `GET /health` и `GET /health/db`; остальные операции заморожены в контракте и будут реализованы в Спринтах 1–2. Для разработки web до готовности backend используйте Prism по `openapi.yaml`. FastAPI `/docs` сейчас показывает только health-маршруты — это ожидаемо.

## 4. Как запустить backend локально (для сквозных прогонов)

```powershell
cd "D:\Code\BSU\P4MI\Lab1\AI-Coach-backend"
Copy-Item .env.example .env   # задать DATABASE_URL, SECRET_KEY, SEED_*_PASSWORD
docker compose up -d db       # или локальный PostgreSQL
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m alembic upgrade head
python scripts/seed_db.py
python scripts/import_csv.py
uvicorn app.main:app --reload
```

Тестовые пользователи создаются `scripts/seed_db.py`, только если в env/`.env` заданы `SEED_ADMIN_EMAIL`/`SEED_ADMIN_PASSWORD` и `SEED_USER_EMAIL`/`SEED_USER_PASSWORD` (пароль ≥ 8 символов). В репозитории паролей нет — используйте свои значения из локального `.env`. Тестовый пользователь создаётся с уровнем `Beginner`, инвентарём `Body Only`, `Dumbbell`, `Bands` и ограничением `Spine (Позвоночник)`.

Проверка контракта и тестов:

```powershell
python api-tests/validate_contract.py
$env:TEST_DATABASE_URL = "postgresql+pg8000://<user>:<password>@localhost:5432/ai_coach_test"
python -m pytest -q --cov=app --cov-fail-under=60
```

## 5. Ответы на вопросы из `lr7/questions.md`

| Вопрос B | Ответ роли A |
| -------- | ------------ |
| 3. Когда A реализует бизнес-логику эндпоинтов? | Следующий чат роли A — Спринт 1: регистрация/вход/JWT/`me`/сброс пароля, `PUT /api/users/me/profile`, `GET /api/workouts/form-data`, каталог `GET /api/exercises` + карточка. После push A обновит вики/журнал с коммитом и примерами запросов/ответов. Генерация, feedback/replace, история, статистика, админка — Спринт 2. Контракт не меняется без согласования. |
| 4. `Other` → `None` в справочнике | Да, API отдаёт `None`. Подпись в UI «Без инвентаря» — ок, оставляем. |
| 5. Тексты `detail` ошибок | Планируемые точные тексты: дубликат email при регистрации — `400`, `detail: "Пользователь с таким email уже существует"` (именно `email`); неверный вход — `401`, `detail: "Неверный email или пароль"`; невалидный/просроченный JWT — `401`, `detail: "Не удалось проверить учетные данные (Токен недействителен)"`; нет прав — `403`, `detail: "Доступ запрещён"`; ресурс не найден — `404`, `detail: "Ресурс не найден"`; нет аналога для замены — `409`, `detail: "Нет безопасной альтернативы для замены упражнения"`. A реализует и зафиксирует их в Спринте 1/2; B может использовать fallback-тексты, но лучше показывать `detail` с сервера. |
| 6. JWT в `localStorage` | Для ЛР8/ЛР9 оставляем `Bearer`-токен в `localStorage` под контракт OAuth2PasswordBearer; риск XSS зафиксировать в отчёте и закрыть CSP. Переход на httpOnly-cookie не планируется. |
| 2. Секреты SonarQube | Нужны `SONAR_TOKEN` и `SONAR_HOST_URL` в Settings → Secrets → Actions для `AI-Coach-backend`, `AI-Coach-mobile` и `AI-Coach-web`. Пока их нет, job `sonar` в backend/mobile пропускает сканирование с warning; quality gate не подтверждён. |
| 1. Push в `AI-Coach-web` (403) | Не блокер роли A; web-репозиторий вне моей зоны. Локальные коммиты B нужно запушить из аккаунта с доступом, предварительно сделав `git pull --rebase`. |

## 6. Договорённости и вопросы, которые ещё нужно держать в голове

1. **Датасет:** фактически 2909 строк × 41 колонка (34 признака в `features`), а не 45, как в плане; работаем с фактическим CSV.
2. **Замена упражнения:** `replace` обновляет упражнение в слоте, сбрасывает `is_skipped`, сохраняет новое `xai`, пишет `feedback.rating = -1`; при отсутствии альтернативы — `409`. Если B нужно другое поведение — сообщить до реализации Спринта 2.
3. **Изменение контракта:** после заморозки — только осознанно и прозрачно: `openapi.yaml` + `api-tests/validate_contract.py` (включая `FROZEN_OPERATION_IDS` при добавлении операций) + запись в журнале/отчёте для B и сообщение пользователю. `validate_contract.py` блокирует неожиданные/пропавшие `operationId`.
4. **Sonar quality gate** не подтверждён, пока нет секретов; не писать в отчётах, что Sonar пройден.
5. **Локальный Docker** у A мог быть недоступен, но CI job `docker` подтвердил сборку и запуск; при изменении Dockerfile/compose обязательно проверять job после push.

## 7. Что от роли B ожидается по плану (напоминание границ)

Роль A не выполняет и не редактирует: `AI-Coach-web/**`, ЛР6, ЛР9 (Playwright/POM, UI/API-тесты, отчёты о дефектах), финальные отчёты и презентацию. Роль A присылает разделы отчётов по backend/mobile/API/нагрузке, метрикам и коммитам по мере готовности Спринтов 1–4.
