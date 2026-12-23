# Проверки ЛР8

**Дата фиксации:** 23.12.2026  
**Назначение:** сводка фактически выполненных проверок по ЛР8 с доказательствами и ограничениями. Краткий отчёт — [Лабораторная-8](../Лабораторная-8.md), детали MCP — [Проверка MCP-сервера на PostgreSQL (ЛР8)](mcp/README.md).

> **Важно о SonarQube.** Job `sonar` присутствует в CI-пайплайнах, но **quality gate не подтверждён**: в `AI-Coach-web` и `AI-Coach-mobile` секреты сканирования не заданы (шаг пропускается), в `AI-Coach-backend` job `sonar` завершается ошибкой и не блокирует workflow. Нигде в отчётах не утверждается, что quality gate пройден.

---

## 1. Backend и контракт API

Команды выполнялись 23.12.2026 в `AI-Coach-backend` на PostgreSQL 17 (отдельный временный кластер, порт 55433; на момент первичного прогона Docker daemon был недоступен; позднее стек `db + api + mcp` дополнительно проверен через Docker Compose — см. раздел 2).

| Проверка | Команда | Фактический результат |
| --- | --- | --- |
| Контракт OpenAPI | `python api-tests/validate_contract.py` | `paths=31 operations=44 unique_operation_ids=True refs=63 missing_refs=0`; `POST/PUT without requestBody: []`; `Paths outside /api (кроме health): []`; `Missing/Unexpected operationIds: []`; `Frozen contract problems: []`; `OpenAPI structural errors: []`; `OpenAPI contract checks passed` |
| Тесты и покрытие | `python -m pytest -q --cov=app --cov-fail-under=60` | **169 passed**, 3 warnings, 58.53 s; покрытие `app` — **97,24 %** (порог 60 % достигнут) |
| Контракт не изменялся | сравнение с ЛР7 | `openapi/openapi.yaml` — 31 путь / 44 операции, без изменений |

Покрытие ключевых модулей backend: `app/services/recommender.py` — 99 %, `app/services/workouts.py` — 96 %, `app/services/admin.py` — 90 %, `app/services/audit.py` — 100 %, `app/services/users.py` — 96 % (вывод `pytest --cov`).

---

## 2. MCP-сервер на PostgreSQL

| Проверка | Инструмент | Результат | Доказательство |
| --- | --- | --- | --- |
| Список примитивов | MCP Inspector CLI 2.13.0 (streamable-http, порт 8001) | 4 tool, 3 resource (1 статический + 2 шаблона), 3 prompt | [`mcp/evidence/`](mcp/evidence/), [протокол](mcp/README.md) |
| Вызовы tools | MCP Inspector CLI | `request_safe_workout_plan` → `workout_id=1`, `excluded_count=245`, 7 слотов; `find_exercise_replacement` → замена `Square Hop` → `Alternate Leg Diagonal Bound`; `log_coaching_feedback` → `rating=8`; `register_injury_constraint` → `Knee (Колени)` / `Knee_Load` | [`inspector_call_generate.json`](mcp/evidence/inspector_call_generate.json) и др. |
| Чтение resources | MCP Inspector CLI | `profile://user/2`, `guidelines://safety-rules`, `history://user/2/recent-sessions` возвращают данные из PostgreSQL без пароля/хеша | [`inspector_res_*.json`](mcp/evidence/) |
| Промпты | MCP Inspector CLI | 3 промпта отрендерены с аргументами | [`inspector_prompt_*.json`](mcp/evidence/) |
| Ошибка валидации | MCP Inspector CLI | `perceived_effort=11` → `{"ok": false, "code": "VALIDATION_ERROR"}` | [`inspector_call_feedback_error.json`](mcp/evidence/inspector_call_feedback_error.json) |
| stdio-транспорт | Python MCP SDK 1.30.0 | `serverInfo: ai-fitness-coach 1.30.0`, 4 tools, 3 resources/шаблона, 3 prompts, чтение resource и рендер промпта | [`mcp_stdio_client.txt`](mcp/evidence/mcp_stdio_client.txt) |
| Аудит | SQL-запрос к `agent_audit_log` и `GET /api/admin/audit-log` | 8 записей MCP (`actor=mcp-agent`): 7 `success`, 1 `error`; видны в админском API | [`audit_rows.txt`](mcp/evidence/audit_rows.txt), [`admin_audit_api.json`](mcp/evidence/admin_audit_api.json) |
| Маскирование секретов | `app.services.audit.log_audit` на тестовом payload + чтение из БД | `password`, `api_key`, `access_token` сохранены как `***`, несекретное поле `safe` сохранено | [`masking_probe.txt`](mcp/evidence/masking_probe.txt), [`masking_row.txt`](mcp/evidence/masking_row.txt) |
| Docker Compose стек (`db + api + mcp`) | `docker compose up -d --build --wait` (копия compose с хостовыми портами 18000→api:8000, 55434→db:5432 из-за занятых локальных портов; MCP — 8001), `docker ps`, REST-запросы, MCP Inspector CLI, SQL в контейнере | все 3 контейнера `healthy`; `/health`, `/health/db` — ok; 2909 упражнений, 2 пользователя; MCP Inspector: 4 tools / 3 resources / 3 prompts; вызваны все 4 tools, прочитаны 3 resources, отрендерены 3 prompts; 7 записей `mcp-agent` в аудите; маскирование `***` подтверждено в контейнерной БД | [`mcp/evidence/docker/`](mcp/evidence/docker/), [протокол](mcp/README.md) |

**Ограничение:** MCP не подключался к Claude Desktop/Cursor и не размещался на Render (`render.yaml` описывает только REST API); проверены официальный MCP Inspector CLI (streamable-http) и Python MCP SDK (stdio) на локальном PostgreSQL и на стеке Docker Compose.

---

## 3. Мобильное приложение

| Проверка | Команда | Результат |
| --- | --- | --- |
| Модульные тесты | `npm test` в `AI-Coach-mobile` | **7 файлов, 45 тестов passed** (проверено 23.12.2026) |
| Проверка типов | `npm run typecheck` | 0 ошибок |
| Android-экспорт | `npx expo export --platform android` | успешно в CI run [50786117133](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/50786117133) |
| CI mobile | GitHub Actions | run 50786117133 на `5fdfa69` — success; job `sonar` — success, шаг сканирования пропущен без секретов |

**Ограничение:** запуск на реальном устройстве/эмуляторе и EAS-сборка не выполнялись; скриншоты экранов mobile на устройстве отсутствуют.

---

## 4. Веб-приложение (состояние последнего закоммиченного `master`)

На момент подготовки промежуточной версии отчёта в `AI-Coach-web` закоммичен `fababff`: лендинг, вход/регистрация, каталог, API-клиент, дизайн-система; остальные экраны ЛР8 находятся в разработке.

| Проверка | Результат | Доказательство |
| --- | --- | --- |
| `typecheck`, `lint`, `test`, `build` | 35 тестов passed; покрытие `src/lib/**` 99,66 % строк / 98,79 % ветвей; build — 11 маршрутов | CI run [50079193232](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/50079193232) |
| CI web | success: `quality`, `sonar` (скан пропущен), `build` | ссылка выше |
| Lighthouse mobile, W3C Validator, скриншоты 320–1920 в Chrome/Firefox/Edge | будут выполнены после завершения экранов web и зафиксированы фактическими значениями | — |

---

## 5. CI и облако

| Репозиторий | Последний прогон | Коммит | Итог workflow | Job-детали |
| --- | --- | --- | --- | --- |
| [AI-Coach-backend](https://github.com/fpmi-hci-2026/AI-Coach-backend) | [51394698226](https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/51394698226) (ранее [50789031019](https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/50789031019) на `bd3861f`) | `011e9a3` | success | `Контракт OpenAPI` — success; `Тесты и покрытие (PostgreSQL)` — success; `Сборка и smoke-проверка Docker` — success; `SonarQube (quality gate)` — **failure** (non-blocking, gate не подтверждён) |
| [AI-Coach-mobile](https://github.com/fpmi-hci-2026/AI-Coach-mobile) | [51394705886](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/51394705886) (ранее [50786117133](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/50786117133) на `5fdfa69`) | `8809dbb` | success | `Тесты и проверка типов` — success; `SonarQube (quality gate)` — success, шаг сканирования skipped |
| [AI-Coach-web](https://github.com/fpmi-hci-2026/AI-Coach-web) | [50079193232](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/50079193232) | `fababff` | success | `Качество и тесты` — success; `SonarQube quality gate` — success, шаг сканирования skipped; `Сборка` — success |

Облачные URL (проверялись в ЛР7; актуальная повторная проверка после готовности web будет добавлена): backend [https://ai-coach-backend-8im3.onrender.com](https://ai-coach-backend-8im3.onrender.com), web [https://ai-coach-web-tau.vercel.app](https://ai-coach-web-tau.vercel.app).
