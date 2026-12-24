# Проверки ЛР8

**Дата фиксации:** 23.12.2026 (разделы 4.3 Lighthouse, 4.1 скриншоты и 5 облако обновлены 24.12.2026)  
**Назначение:** сводка фактически выполненных проверок по ЛР8 с доказательствами и ограничениями. Краткий отчёт — [Лабораторная-8](../Лабораторная-8.md), детали MCP — [Проверка MCP-сервера на PostgreSQL (ЛР8)](mcp/README.md), галерея — [Скриншоты ЛР8](screenshots/README.md).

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
| Docker Compose стек (`db + api + mcp`) | `docker compose up -d --build --wait` (копия compose с хостовыми портами `18000→api:8000`, `55434→db:5432` из-за занятых локальных портов; MCP — `8001`), `docker ps`, REST-запросы, MCP Inspector CLI, SQL в контейнере | все 3 контейнера `healthy`; `/health`, `/health/db` — ok; 2909 упражнений, 2 пользователя; MCP Inspector: 4 tools / 3 resources / 3 prompts; вызваны все 4 tools, прочитаны 3 resources, отрендерены 3 prompts; 7 записей `mcp-agent` в аудите; маскирование `***` подтверждено в контейнерной БД | [`mcp/evidence/docker/`](mcp/evidence/docker/), [протокол](mcp/README.md) |

**Ограничение:** MCP не подключался к Claude Desktop/Cursor и не размещался на Render (`render.yaml` описывает только REST API); проверены официальный MCP Inspector CLI (streamable-http) и Python MCP SDK (stdio) на локальном PostgreSQL и на стеке Docker Compose.

---

## 3. Мобильное приложение

| Проверка | Команда | Результат |
| --- | --- | --- |
| Модульные тесты | `npm test` в `AI-Coach-mobile` | **7 файлов, 45 тестов passed** (проверено 23.12.2026) |
| Проверка типов | `npm run typecheck` | 0 ошибок |
| Android-экспорт | `npx expo export --platform android` | успешно в CI run [51394705886](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/51394705886) |
| CI mobile | GitHub Actions | run 51394705886 на `8809dbb` — success; job `sonar` — success, шаг сканирования пропущен без секретов |

**Ограничение:** запуск на реальном устройстве/эмуляторе и EAS-сборка не выполнялись; скриншоты экранов mobile на устройстве отсутствуют.

---

## 4. Веб-приложение

### 4.1. Экраны, сценарии и адаптивность

Проверка выполнена 23.12.2026 на локальном production-стеке `AI-Coach-web/e2e/docker-compose.e2e.yml` (PostgreSQL 16 + backend :8000 + Next.js standalone :3000) через Playwright (Chromium, Firefox, Microsoft Edge):

- сценарий: вход → каталог → генерация плана (`Quadriceps`/`Glutes`, 45 мин) → XAI-модалка → выполнение → оценка 8/10 → замена упражнения (`Seated Glute` → `Glute Kickback`) → завершение → история → профиль → ИИ-помощник → админка; не-администратор на `/admin` получает экран 403; ошибок JS/консоли — **0**;
- адаптивность: на 320 px найден и исправлен горизонтальный скролл шапки лендинга (`scrollWidth=365` → `320`, коммит `71565ad`); после исправления на 320 px проверены все ключевые маршруты (`/`, `/login`, `/register`, `/forgot-password`, `/catalog`, `/generator`, `/history`, `/profile`, `/assistant`, `/workout/1`, `/admin`) — `scrollWidth = clientWidth = 320`, прокрутка по X равна 0;
- снято **36 скриншотов web** (320/375/768/1440/1920 px; Chromium, Firefox, Edge) — [`screenshots/`](screenshots/README.md), журнал — [`screenshots-run.txt`](checks/screenshots-run.txt), шаги и результаты — [`browser-scenarios.json`](checks/browser-scenarios.json) (оба файла относятся к прогону 23.12.2026, исторические данные не переписывались). 24.12.2026 после добавления сортировки каталога обновлены `catalog-1440.png`, `catalog-375.png`, `catalog-1440-firefox.png`, `generator-form-1440.png`, `generator-plan-1440.png`, `generator-plan-375.png`, а также добавлены 5 облачных скриншотов (итого 41 PNG);
- в `/assistant` локальный Nu HTML Checker нашёл `aria-label` на `div` без роли — исправлено добавлением `role="group"` (`71565ad`).

### 4.2. Unit и E2E

| Проверка | Результат | Доказательство |
| --- | --- | --- |
| Unit web (Vitest) | **86 тестов**, покрытие `src/lib/**` **98,94 %** строк / 97,90 % ветвей / 100 % функций | CI [51418426011](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51418426011), README web |
| E2E (ЛР9) | 190 исполнений (23 API + 166 UI + 1 setup), 0 failed/skipped/flaky локально; k6 p95 12,46 мс, 0 % ошибок; 4 дефекта red→green | [Лабораторная-9](../Лабораторная-9.md), [`lr9/test-report.md`](../lr9/test-report.md) |
| CI web / E2E | CI run [51423412823](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51423412823) (`71565ad`) — success; финальный E2E run [51423412952](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51423412952) (`71565ad`) — success (Docker-стек, k6, Playwright, отчёты и артефакты); предыдущий E2E run [51418425865](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51418425865) (`0c44dba`) — success | GitHub Actions |

### 4.3. Lighthouse mobile

Локальный production-стек, Lighthouse 12 CLI (12.8.2), `form-factor=mobile`, экран 360×640 DPR 2, замеры 24.12.2026 17:44–17:46 +03:00; для защищённых страниц (/admin, /generator) — авторизация через профиль браузера (JWT в `localStorage`). Полная сводка — [`checks/lighthouse-summary.json`](checks/lighthouse-summary.json), raw LHR сохранены в [`checks/lhr/`](checks/lhr/): `home.json`, `login.json`, `register.json`, `forgot-password.json`, `admin.json`, `generator.json`, `generator_run1.json`, `generator_run2.json`.

| Страница | Performance | Accessibility | Best Practices | LCP | CLS | TBT |
| --- | --- | --- | --- | --- | --- | --- |
| `/` | **97** | **100** | **100** | 2,4 с | 0 | 90 мс |
| `/login` | **97** | **100** | **100** | 2,6 с | 0 | 70 мс |
| `/register` | **97** | **100** | **100** | 2,6 с | 0 | 60 мс |
| `/forgot-password` | **97** | **100** | **100** | 2,6 с | 0 | 70 мс |
| `/admin` (под admin) | **99** | **100** | **100** | 1,5 с | 0 | 110 мс |
| `/generator` (под user) | **100 / 100 / 100** (3 прогона) | **100** | **100** | 1,5 с | 0 | 60–70 мс |

Порог **Performance / Accessibility / Best Practices ≥ 90 выполнен на всех проверенных страницах**, включая `/generator` (3 прогона: 100/100/100, CLS 0 на каждом). Для достижения порога выполнены оптимизации: локальные woff2 latin+cyrillic с `<link rel="preload">` и метрически скорректированным fallback-шрифтом (устранён CLS при swap шрифта), отключён агрессивный prefetch ссылок, устранён layout-shift загрузки справочников в `/generator` (загрузочное состояние без сдвига формы), `AuthProvider` вынесен из корневого layout публичных страниц. Ограничение по `/generator` снято.

### 4.4. W3C-валидация

- Внешний `https://validator.w3.org/nu/?doc=...` 23.12.2026 отдавал служебную страницу **«W3C Status - System intrusion»** и проверку не выполнял (зафиксировано).
- Использован локальный официальный **Nu HTML Checker** (`vnu-jar` 26.12.22) с флагами `--also-check-css --also-check-svg` по сохранённому HTML 11 страниц (`/`, `/login`, `/register`, `/forgot-password`, `/catalog`, `/generator`, `/history`, `/profile`, `/assistant`, `/workout/1`, `/admin`): **ошибок — 0**.
- Информационные замечания (не ошибки): «Article lacks heading» — admin 5, history 6; «Section lacks heading» — generator 1, workout 1. Полный результат — [`checks/w3c-vnu-results.json`](checks/w3c-vnu-results.json).

---

## 5. Облако (Render и Vercel)

Проверка 24.12.2026 16:57–16:58 +03:00, подробности — [`checks/cloud-checks.txt`](checks/cloud-checks.txt):

- **Render backend:** `GET /health` → 200 за 0,57 с `{"status":"ok","version":"1.0.0"}`; `GET /health/db` → 200 за 0,23 с `{"status":"ok","database":"ok"}`; `GET /api/workouts/form-data` → 200 за 0,30 с (591 байт); `GET /openapi.json` → 31 путь, включая `/api/workouts/generate` и `/api/admin/stats`; `GET /api/exercises?skip=0&limit=1` → 200, `Content-Range: exercises 0-0/2909`; `POST /api/workouts/generate` без токена → 401; CORS с Origin Vercel → 200 с `Access-Control-Allow-Origin: https://ai-coach-web-tau.vercel.app`.
- **Vercel web:** `https://ai-coach-web-tau.vercel.app` — `/`, `/login`, `/register`, `/catalog`, `/generator`, `/history`, `/profile`, `/admin`, `/assistant`, `/forgot-password` отвечают 200 (0,31–0,70 с); главная содержит `logo.svg` и `icon-192`; защищённые маршруты в браузере выполняют клиентский редирект на `/login?next=...`.
- **Свежие облачные скриншоты (24.12.2026, 1440×900):** [`screenshots/cloud-vercel-home-1440.png`](screenshots/cloud-vercel-home-1440.png), [`cloud-vercel-login-1440.png`](screenshots/cloud-vercel-login-1440.png), [`cloud-vercel-generator-1440.png`](screenshots/cloud-vercel-generator-1440.png), [`cloud-render-health.png`](screenshots/cloud-render-health.png), [`cloud-render-docs.png`](screenshots/cloud-render-docs.png).

---

## 6. CI (последние прогоны на 23.12.2026)

| Репозиторий | Прогон | Коммит | Итог workflow | Job-детали |
| --- | --- | --- | --- | --- |
| [AI-Coach-backend](https://github.com/fpmi-hci-2026/AI-Coach-backend) | [51394698226](https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/51394698226) | `011e9a3` | success | `Контракт OpenAPI` — success; `Тесты и покрытие (PostgreSQL)` — success; `Сборка и smoke-проверка Docker` — success; `SonarQube (quality gate)` — **failure** (non-blocking, gate не подтверждён) |
| [AI-Coach-mobile](https://github.com/fpmi-hci-2026/AI-Coach-mobile) | [51394705886](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/51394705886) | `8809dbb` | success | `Тесты и проверка типов` — success; `SonarQube (quality gate)` — success, шаг сканирования skipped |
| [AI-Coach-web](https://github.com/fpmi-hci-2026/AI-Coach-web) CI | [51423412823](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51423412823) (ранее [51418426011](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51418426011) на `0c44dba`) | `71565ad` | success | `Качество и тесты` — success; `SonarQube quality gate` — success, шаг сканирования skipped; `Сборка` — success |
| [AI-Coach-web](https://github.com/fpmi-hci-2026/AI-Coach-web) E2E | [51423412952](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51423412952) (предыдущий успешный [51418425865](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51418425865) на `0c44dba`) | `71565ad` | success | Docker-стек (`db + api + web`), k6 smoke, Playwright (API + UI + visual + a11y), отчёты и артефакты; 190 исполнений |

**SonarQube:** quality gate не подтверждён (см. предупреждение в начале страницы).
