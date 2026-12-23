# Архитектура клиентов, API и MCP (ЛР8)

Страница описывает архитектуру решения AI Coach в объёме лабораторной работы №8: завершённый backend с рекомендательным ядром и администрированием, MCP-сервер на PostgreSQL, мобильное приложение и веб-приложение. Краткий отчёт — на странице [Лабораторная-8](../Лабораторная-8.md).

![Архитектура AI Coach в ЛР8](architecture-overview.svg)

*Рисунок 1. Обзорная архитектура: web, mobile и MCP-клиент → REST API (8000) и MCP-сервер (8001) → общий сервисный слой → PostgreSQL 16; CI/CD и облачное развёртывание.*

---

## 1. Серверная часть и REST API

| Компонент | Реализация | Где смотреть |
| --- | --- | --- |
| Web-фреймворк | FastAPI + Uvicorn, OpenAPI 3.0.3 (31 путь / 44 операции) | [openapi.yaml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/openapi/openapi.yaml), [README backend](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/README.md) |
| БД и ORM | PostgreSQL 16, SQLAlchemy 2, Alembic (`0001_initial_schema`, 14 таблиц) | [app/models/models.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/models/models.py), [alembic/](https://github.com/fpmi-hci-2026/AI-Coach-backend/tree/master/alembic) |
| Пользователи | регистрация, JWT HS256 (7 дней), bcrypt, профиль (уровень/инвентарь/ограничения), сброс пароля | [app/api/users.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/api/users.py), [app/services/users.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/services/users.py) |
| Каталог | 2909 упражнений, поиск, фильтры, пагинация, `Content-Range`, карточка | [app/api/exercises.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/api/exercises.py), [app/services/catalog.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/services/catalog.py) |
| Рекомендательное ядро | `SafetyFilter` (100 % исключение активных флагов ограничений) → фильтр инвентаря → `RecommenderSystem` (k-NN/косинус, веса из активного профиля, слова сложности) → `TemplateEngine` (разминка → основные слоты → заминка) → XAI | [app/services/recommender.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/services/recommender.py) |
| Тренировки | генерация и сохранение плана, детали, feedback (1–10 или −1), безопасная замена (409 при отсутствии аналога), история, статистика | [app/api/workouts.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/api/workouts.py), [app/services/workouts.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/services/workouts.py) |
| Администрирование | CRUD ограничений/инвентаря/слов сложности, профили весов (ровно один активный), пользователи и роли, упражнения, аудит, статистика | [app/api/admin.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/api/admin.py), [app/services/admin.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/services/admin.py) |
| Аудит и безопасность | `agent_audit_log`, рекурсивное маскирование секретных полей `***`, `require_admin`, in-process rate limiting `/api/users/*` | [app/services/audit.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/services/audit.py), [app/api/deps.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/app/api/deps.py) |

Контракт OpenAPI в ЛР8 **не изменялся**: все 44 операции реализованы по замороженной спецификации; соответствие проверяется тестом `tests/test_contract_routes.py` и `api-tests/validate_contract.py`.

---

## 2. MCP-сервер на PostgreSQL

MCP-сервер перенесён с прототипа SQLite на PostgreSQL проекта и использует общий сервисный слой backend:

- **Tools (4):** `request_safe_workout_plan`, `find_exercise_replacement`, `log_coaching_feedback`, `register_injury_constraint`.
- **Resources (3):** `profile://user/{user_id}`, `guidelines://safety-rules`, `history://user/{user_id}/recent-sessions`.
- **Prompts (3):** `workout_consultation`, `exercise_troubleshooting`, `post_workout_debrief`.
- **Транспорты:** `stdio` (`python -m mcp_server.server`) и `streamable-http` (`MCP_TRANSPORT=http`, порт 8001, путь `/mcp`).
- **Аудит:** каждый вызов tool и чтение resource пишутся в `agent_audit_log` с `actor="mcp-agent"`; ошибки валидации и отказы — со статусами `error`/`denied`; секретные ключи маскируются.
- **Код:** [mcp_server/core.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/mcp_server/core.py), [mcp_server/server.py](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/mcp_server/server.py), [docker-compose.yml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/docker-compose.yml) (сервис `mcp`, порт 8001).

Подробный протокол фактической проверки 4 tools / 3 resources / 3 prompts, аудита и маскирования — на странице [Проверка MCP-сервера на PostgreSQL (ЛР8)](mcp/README.md).

---

## 3. Веб-приложение

Стек: Next.js 16 (App Router) + React 19 + TypeScript strict, дизайн-токены ЛР5 в CSS custom properties, Vitest для модульных тестов.

- Маршруты: `/` (лендинг), `/login`, `/register`, `/catalog`; личный кабинет: `/generator`, `/history`, `/profile`, `/admin`; выполнение тренировки и ИИ-помощник — в объёме ЛР8.
- Слои: `src/lib/api` (типизированный клиент по замороженному контракту, `ApiError`), `src/lib/auth` (хранение JWT, тексты ошибок), `src/lib/validation.ts`, `src/components` (оболочка, формы, каталог, экраны).
- Защита маршрутов: `AuthProvider` → `ProtectedShell` → `ProtectedRoute` (редирект неавторизованного на `/login?next=…`, проверка роли `admin` для `/admin`); `AppShell` — адаптивная оболочка с фиксированной шапкой и нижней мобильной навигацией.
- Доступность: контраст ключевых пар ≥ 4.5:1 (исправлен зелёный `#15803D` — 5,02:1), видимый `focus-visible`, skip-link, `prefers-reduced-motion`, тач-цели ≥ 44 px, семантика и ARIA.
- Архитектурная схема ЛР7: [`lr7/web-architecture.svg`](../lr7/web-architecture.svg); дизайн-система: [AI-Coach-web/docs/design-system.md](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/docs/design-system.md).

**Реализация ЛР8–ЛР9:** завершены все экраны — лендинг, вход/регистрация, восстановление пароля (`/forgot-password`, `/reset-password`), каталог, генератор (`/generator`), выполнение тренировки (`/workout/[workoutId]`), история (`/history`), профиль (`/profile`), админка (`/admin`) и ИИ-помощник (`/assistant`); добавлены логотип и favicon (`public/logo.svg`, `favicon.ico`, `apple-touch-icon.png`, `icon-192/512.png`). Скриншоты и проверки web (Lighthouse, W3C Nu Checker, разрешения 320–1920, Chromium/Firefox/Edge) — в [Лабораторная-8](../Лабораторная-8.md) и [Проверках ЛР8](checks.md).

---

## 4. Мобильное приложение

Стек: Expo, React Native, React 19, TypeScript; навигация — стек входа/регистрации и нижние вкладки; хранение JWT — `expo-secure-store`.

| Блок | Реализация | Файлы |
| --- | --- | --- |
| Генератор | анкета (мышцы до 8, длительность 30–120, уровень, инвентарь, ограничения), `POST /api/workouts/generate`, `GET /api/workouts/{id}`, блок `safety`, XAI, экран плана | [GeneratorScreen.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/screens/GeneratorScreen.tsx) |
| Выполнение | карточка упражнения, таймер отдыха, оценка 1–10, пропуск `-1`, замена с обработкой 409, прогресс, итоги | [WorkoutExecutionScreen.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/screens/WorkoutExecutionScreen.tsx) |
| История и статистика | `GET /api/workouts/stats` (7/30/90 дней), история с пагинацией через `Content-Range`, раскрытие состава | [HistoryScreen.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/screens/HistoryScreen.tsx) |
| Офлайн-кэш | последний план в AsyncStorage, открытие из кэша, обработка битого JSON | [planCache.ts](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/storage/planCache.ts) |
| 55+, safe-area, iPad | `SafeAreaProvider`/`useSafeAreaInsets`, боковая панель при ширине ≥ 768 px, `orientation: default`, иконки `assets/icon.png` и `adaptive-icon.png` | [src/theme/](https://github.com/fpmi-hci-2026/AI-Coach-mobile/tree/master/src/theme), [app.json](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/app.json) |

Архитектурная схема ЛР7: [`lr7/mobile-architecture.svg`](../lr7/mobile-architecture.svg). Запуск на реальном устройстве/эмуляторе не выполнялся (нет эмулятора в окружении); проверки — модульные тесты, `tsc --noEmit`, `expo export --platform android`.

---

## 5. Развёртывание и CI

| Контур | Реализация | Документация |
| --- | --- | --- |
| Локальный стек | `docker compose`: `db` (PostgreSQL 16, 5432), `api` (8000), `mcp` (8001) | [docker-compose.yml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/docker-compose.yml), [docs/infra.md](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/docs/infra.md) |
| Backend в облаке | Render: `https://ai-coach-backend-8im3.onrender.com` (Docker, PostgreSQL, healthcheck `/health`) | [render.yaml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/render.yaml) |
| Web в облаке | Vercel: `https://ai-coach-web-tau.vercel.app` | [docs/infra.md web](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/docs/infra.md) |
| CI backend | `contract` → `test` (PostgreSQL, 169 тестов, покрытие 97,24 %) → `sonar` → `docker` (api+db+mcp); Sonar quality gate не подтверждён | [.github/workflows/ci.yml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/.github/workflows/ci.yml) |
| CI web | `quality` (typecheck, lint, тесты, покрытие) → `sonar` → `build`; Sonar-скан пропускается без секретов | [.github/workflows/ci.yml](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/.github/workflows/ci.yml) |
| CI mobile | `typecheck` (45 тестов, `tsc --noEmit`, Android export) → `sonar`; Sonar-скан пропускается без секретов | [.github/workflows/ci.yml](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/.github/workflows/ci.yml) |

Подробные результаты проверок — на странице [Проверки ЛР8](checks.md) и в [Инфраструктура и CI AI Coach](../Инфраструктура%20и%20CI%20AI%20Coach.md).
