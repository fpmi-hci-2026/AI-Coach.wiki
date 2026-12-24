# Инфраструктура и CI AI Coach

> ⚠️ Страница описывает состояние на дату ЛР7. Актуальные цифры и архитектура — [[Лабораторная-8]], [[Лабораторная-9]], [[lr8/architecture|Архитектура ЛР8]].

Страница описывает непрерывную интеграцию, Docker-окружение и конфигурацию развёртывания, настроенные в ходе лабораторной работы «Разработка API и серверной части приложения». Краткий отчёт — на странице [[Лабораторная-7]].

![Схема CI GitHub Actions](lr7/ci-pipeline.svg)

*Рисунок 1. Схема CI-пайплайнов трёх репозиториев: проверки качества и тесты выполняются до сборки; последние прогоны на `master` успешны.*

---

## 1. CI по репозиториям

| Репозиторий | Порядок job | Что проверяется | Успешный прогон на `master` | Итог |
| --- | --- | --- | --- | --- |
| [AI-Coach-backend](https://github.com/fpmi-hci-2026/AI-Coach-backend) | `contract` → `test` → `sonar` → `docker` | OpenAPI-валидация и `validate_contract.py`; PostgreSQL 16, Alembic, 87 pytest-тестов, покрытие ≥ 60 %; SonarQube; сборка образа и smoke стека | [50047975586](https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/50047975586) (`9bbf594`) | success |
| [AI-Coach-web](https://github.com/fpmi-hci-2026/AI-Coach-web) | `quality` → `sonar` → `build` | `typecheck`, `lint`, 35 тестов с покрытием, артефакт `coverage`; SonarQube; `next build` | [50079193232](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/50079193232) (`fababff`) | success |
| [AI-Coach-mobile](https://github.com/fpmi-hci-2026/AI-Coach-mobile) | `typecheck` → `sonar` | `npm test` (24 теста), `tsc --noEmit`; SonarQube | [50047995341](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/50047995341) (`d6f42aa`) | success |

Все workflow запускаются на `push` в `master`, `main`, `develop`, `lab*`, `feature/**`, на `pull_request` и вручную (`workflow_dispatch`), с `concurrency` и минимальными правами `contents: read`.

Файлы workflow:

- backend — [.github/workflows/ci.yml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/.github/workflows/ci.yml);
- web — [.github/workflows/ci.yml](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/.github/workflows/ci.yml);
- mobile — [.github/workflows/ci.yml](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/.github/workflows/ci.yml).

### 1.1. Backend CI: состав job

| Job | Шаги | Артефакты / проверки |
| --- | --- | --- |
| `contract` | `openapi-spec-validator openapi/openapi.yaml`; `python api-tests/validate_contract.py` | 31 путь / 44 операции, замороженные `operationId`, отсутствие путей вне `/api` кроме health |
| `test` | Сервис PostgreSQL 16; `pip install -r requirements.txt`; `alembic upgrade head`; `pytest --cov=app --cov-fail-under=60`; экспорт Swagger | `coverage.xml`, `openapi/openapi.json`, `openapi/openapi.yaml` |
| `sonar` | Загрузка `coverage-report`; проверка наличия секретов; сканирование с `-Dsonar.qualitygate.wait=true` | В последнем прогоне секреты не заданы — шаг сканирования пропущен |
| `docker` | `docker compose config --quiet`; `docker compose up -d --build --wait`; `curl /health`, `/health/db`; SQL-проверка 2909 упражнений и администратора; `docker compose down -v` | Стек `api` + PostgreSQL 16 |

### 1.2. Web и mobile CI

- **Web:** job `quality` выполняет `npm ci`, `typecheck`, `lint`, `test:coverage` и сохраняет `coverage/`; job `sonar` (`needs: quality`) скачивает покрытие и запускает сканирование при наличии секретов; job `build` (`needs: [quality, sonar]`) выполняет `npm ci` и `npm run build` — сборка запускается только после проверки качества и тестов.
- **Mobile:** job `typecheck` выполняет `npm ci`, `npm test`, `npm run typecheck`; job `sonar` (`needs: [typecheck]`) запускает сканирование при наличии секретов.

### 1.3. SonarQube

| Репозиторий | Конфигурация | Условие запуска |
| --- | --- | --- |
| Backend | [sonar-project.properties](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/sonar-project.properties), projectKey `ai-coach-backend` | `SONAR_TOKEN` задан |
| Web | [sonar-project.properties](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/sonar-project.properties), projectKey `ai-coach-web` | `SONAR_TOKEN` и `SONAR_HOST_URL` заданы |
| Mobile | [sonar-project.properties](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/sonar-project.properties), projectKey `ai-coach-mobile` | `SONAR_TOKEN` задан |

Во всех репозиториях используется `SonarSource/sonarqube-scan-action@v5` с параметром `sonar.qualitygate.wait=true`. Состояние сканирования на текущий момент: в `AI-Coach-web` и `AI-Coach-mobile` секреты `SONAR_TOKEN`/`SONAR_HOST_URL` не заданы, поэтому шаг сканирования пропускается; в `AI-Coach-backend` сканирование запускалось, но задача обработки отчёта в SonarCloud завершилась ошибкой (Quality Gate check timeout / failed background task), поэтому последний прогон backend `50080798367` завершился ошибкой на шаге `sonar`. Успешные прогоны backend без сканирования: `50047975586`, `50079770185`.

---

## 2. Docker-стек и конфигурация развёртывания

![Docker-стек AI Coach](lr7/docker-stack.svg)

*Рисунок 2. Docker-стек: `api` + PostgreSQL 16 в `docker-compose.yml`, standalone-образ web, конфигурация Render.*

| Артефакт | Назначение | Путь |
| --- | --- | --- |
| Dockerfile backend | Образ FastAPI; пользователь `appuser`; healthcheck `/health`; entrypoint `alembic upgrade head` → `seed_db.py` → `import_csv.py --if-empty` → Uvicorn | [Dockerfile](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/Dockerfile) |
| docker-compose.yml | Сервисы `api` (порт 8000) и `db` (PostgreSQL 16, порт 5432, volume `pgdata`) | [docker-compose.yml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/docker-compose.yml) |
| Dockerfile web | Multi-stage `node:22-alpine`, standalone-вывод Next.js, пользователь `nextjs`, порт 3000 | [Dockerfile](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/Dockerfile) |
| render.yaml | Описание web-сервиса Render.com: Docker, plan free, region frankfurt, healthcheck `/health`, `autoDeploy: true` | [render.yaml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/render.yaml) |
| Инструкции | Локальный запуск, Docker, переменные окружения, публикация GHCR и развёртывание Render | [docs/infra.md backend](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/docs/infra.md), [docs/infra.md web](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/docs/infra.md), [docs/infra.md mobile](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/docs/infra.md) |

### 2.1. Переменные окружения backend

| Переменная | Назначение | В render.yaml |
| --- | --- | --- |
| `DATABASE_URL` | Подключение к PostgreSQL (`postgresql+pg8000://...`) | задаётся в панели (`sync: false`) |
| `SECRET_KEY` | Подпись JWT HS256 | генерируется Render (`generateValue: true`) |
| `APP_ENV` | `production` отключает запись токена сброса пароля в лог | `production` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Срок JWT, по умолчанию 10080 (7 дней) | значение по умолчанию |
| `RESET_TOKEN_TTL_MINUTES` | Срок токена сброса пароля, 30 минут | значение по умолчанию |
| `RATE_LIMIT_ENABLED` / `RATE_LIMIT_MAX_REQUESTS` / `RATE_LIMIT_WINDOW_SECONDS` | In-process лимитер `/api/users/*` | `true` / `20` / `60` |
| `CORS_ORIGINS` | Список origin через запятую, включает домен web | задаётся в панели (`sync: false`) |
| `SEED_ADMIN_EMAIL`, `SEED_ADMIN_PASSWORD`, `SEED_USER_EMAIL`, `SEED_USER_PASSWORD` | Учётные записи seed (пароли только через env) | задаются в панели (`sync: false`) |
| `RUN_MIGRATIONS`, `RUN_SEED`, `IMPORT_DATASET` | Автоматические миграции, seed и импорт при старте контейнера | `true` |

---

## 3. Результаты проверок инфраструктуры

| Проверка | Результат | Доказательство |
| --- | --- | --- |
| CI backend | `contract`, `test`, `sonar` (скан пропущен), `docker` — success | [run 50047975586](https://github.com/fpmi-hci-2026/AI-Coach-backend/actions/runs/50047975586) |
| CI web | `quality`, `sonar` (скан пропущен), `build` — success | [run 50079193232](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/50079193232) |
| CI mobile | `typecheck`, `sonar` (скан пропущен) — success | [run 50047995341](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/50047995341) |
| Docker backend | образ собран, стек `api` + PostgreSQL поднят, `/health`, `/health/db`, 2909 упражнений, администратор | CI job `docker` backend |
| Docker compose config | без ошибок | CI job `docker`, шаг `docker compose config --quiet` |

---

## 4. Облачное развёртывание

| Компонент | Сервис | URL | Проверка |
| --- | --- | --- | --- |
| Backend | Render (Docker web service) | [https://ai-coach-backend-8im3.onrender.com](https://ai-coach-backend-8im3.onrender.com) | `/health` — 200, `/health/db` — 200, `/docs` — 200, `/api/exercises?skip=0&limit=1` — 200 (`Content-Range: exercises 0-0/2909`) |
| PostgreSQL | Render PostgreSQL | внутреннее подключение через `DATABASE_URL` | `/health/db` — `{"status":"ok","database":"ok"}` |
| Web | Vercel (Next.js) | [https://ai-coach-web-tau.vercel.app](https://ai-coach-web-tau.vercel.app) | HTTP 200; `NEXT_PUBLIC_API_URL` указывает на Render backend; CORS с доменом Vercel подтверждён |

Конфигурация backend для Render находится в [render.yaml](https://github.com/fpmi-hci-2026/AI-Coach-backend/blob/master/render.yaml); при старте контейнера выполняются миграции, seed и импорт 2909 упражнений. Web развёрнут из репозитория `AI-Coach-web`, переменная `NEXT_PUBLIC_API_URL` задана в настройках проекта Vercel.

---

**Связанные страницы:** [[Лабораторная-7]] · [[Backend и REST API]] · [[Веб-приложение AI Coach]] · [[Мобильное приложение AI Coach]] · [[Вклад участников и коммиты]]
