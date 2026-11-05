# Инфраструктура и CI/CD (ЛР4)

**Проект:** AI-фитнес-ассистент (AI Fitness Coach).  
**Задание 6:** спроектировать инфраструктуру проекта, контейнерное окружение Docker, процессы непрерывной интеграции (CI/CD) с генерацией артефактов Swagger и проверкой качества кода SonarQube, а также развернуть сервисы на облачных платформах.  
**Связанные документы:** [[Лабораторная-4]], [[План работ по бэкенду (ЛР4)]], [[API проекта (ЛР4)]], [[Логическая и физическая модель БД (ЛР4)]], [[Тестирование API и Mock-сервер (ЛР4)]], [[MCP-сервер (ЛР4)]].

---

## 1. Архитектура инфраструктуры (PlantUML)

Инфраструктура объединяет три независимых контура: клиентский уровень, локальную контейнеризацию на Docker Compose и облачные платформы непрерывной поставки.

```plantuml
@startuml AI_Coach_Infrastructure
skinparam componentStyle rectangle
skinparam roundcorner 8
skinparam shadowing false

actor "Пользователь\n(Браузер / Смартфон)" as USER

package "Клиентский контур" {
  component "Web Client\n(Next.js 16 / React 19)\n:3000" as WEB
  component "Mobile Client\n(Expo 58 / React Native)" as MOBILE
}

node "Контейнерное окружение Docker Compose (ai_coach_net)" as DOCKER {
  package "Сервисы приложений" {
    component "Backend API\n(FastAPI / Uvicorn)\n:8000" as API
    component "MCP Server\n(FastMCP / SQLite)\n:8080" as MCP
  }
  
  database "PostgreSQL 16\n:5432" as DB {
    folder "Volume: pgdata" as VOL
    file "001_init.sql\n002_seed.sql" as SEED
  }
}

cloud "CI/CD & Реестры (GitHub)" as GH {
  component "GitHub Actions\n(CI: Contract, Tests, Swagger, Sonar)" as CI
  component "GHCR (ghcr.io)\n(Docker Registry)" as GHCR
  component "GitHub Pages\n(Документация Swagger UI & Wiki)" as PAGES
}

cloud "Облачная инфраструктура (Production / Demo)" as CLOUD {
  component "Render.com\n(Backend Docker Web Service)" as RENDER
  component "Vercel\n(Web Frontend Hosting)" as VERCEL
  database "Neon / Supabase\n(Managed Cloud PostgreSQL)" as CLOUD_DB
}

USER --> WEB : HTTPS :443
USER --> MOBILE : UI
WEB --> API : REST API :8000
MOBILE --> API : REST API :8000

API --> DB : TCP/SQL :5432
API --> MCP : stdio / HTTP :8080
DB ..> VOL : постоянное хранение
SEED ..> DB : автоинициализация схемы

CI --> GHCR : docker build & push (тег v*)
GHCR --> RENDER : pull docker image
RENDER --> CLOUD_DB : DATABASE_URL (SSL)
VERCEL --> RENDER : REST API запросы
CI --> PAGES : публикация Swagger-артефакта

@enduml
```

---

## 2. Состав репозиториев и структура проекта

Проект разделен на слабосвязанные модули:

| Часть | Репозиторий / Путь | Стек | Ответственность |
| :--- | :--- | :--- | :--- |
| **Бэкенд** | `AI-Coach-backend` | Python 3.11, FastAPI, SQLAlchemy, PostgreSQL | REST API, ML-ранжирование, биомеханический SafetyFilter, генерация Swagger |
| **Веб-клиент** | `AI-Coach-web` | Next.js 16, React 19, TypeScript, Tailwind | Адаптивный веб-интерфейс, заполнение анкеты, интерактивный просмотр тренировок |
| **Мобильное приложение** | `AI-Coach-mobile` | Expo 58, React Native 0.88, TypeScript | Мобильный клиент для выполнения тренировок и ввода RPE-оценок |
| **MCP-сервер** | `lr4/mcp-server` | FastMCP, Python 3.11, SQLite 3 | Диалоговый AI-фасад, аудит действий агента, адаптация планов |
| **Документация** | `AI-Coach.wiki` | Markdown, GitHub Pages | Архитектурные отчеты, спецификации API, схемы БД |

---

## 3. Стратегия ветвления в Git (Git Flow)

В репозиториях настроена классическая модель ветвления:

* **`main` (production):** стабильная релизная ветка. Прямые коммиты запрещены. Код попадает сюда только через Pull Request из `develop`. Каждому релизу присваивается семантический тег `v*.*.*`.
* **`develop` (development):** основная интеграционная ветка для тестирования совместной работы компонентов.
* **`feature/<название-задачи>`:** тематические ветки, создаваемые под конкретный Use Case (например, `feature/uc-04-generate-plan`). Вливаются в `develop` после прохождения всех проверок в CI.
* **`hotfix/<описание>`:** ветки экстренных исправлений критических багов на продакшене.

---

## 4. Управление проектом и вклад участников команды

Управление задачами организовано в **GitHub Projects** по канбан-методологии со столбцами:  
`To do` ➔ `In progress` ➔ `To check` (Code Review & CI) ➔ `Done`.

### Распределение обязанностей и вклад в проект

| Участник команды | Роль в проекте | Закрепленные Use Cases и задачи | Основные коммиты и вклад |
| :--- | :--- | :--- | :--- |
| **Тимлид / Backend Lead** | Архитектура API, DevOps, БД | UC-01..UC-04, UC-11..UC-13, UC-24 (Схема PostgreSQL, CI/CD, Dockerfile, `validate_contract.py`) | Инициализация схемы БД, настройка GitHub Actions, экспорт Swagger, деплой на Render |
| **AI / ML Инженер** | MCP-сервер, безопасность | UC-19..UC-23 (Интеграция FastMCP, SafetyFilter, `agent_audit_log`, Prompts) | Разработка `core.py`, `server.py`, тесты MCP, адаптация упражнений при болях |
| **Frontend Разработчик** | Веб-интерфейс | UC-05..UC-08 (Next.js клиент, экраны анкеты, отправка feedback) | Настройка standalone Docker для Next.js, интеграция с REST API бэкенда |
| **Mobile / QA Инженер** | Мобильное приложение, тесты | UC-09, UC-14..UC-18, UC-25 (Каталог, smoke-тесты Prism, админка) | Написание 14 smoke-тестов API, типизация Expo, настройка SonarQube |

---

## 5. Контейнеризация (Docker & Docker Compose)

### 5.1. Бэкенд (`AI-Coach-backend/Dockerfile`)
Образ строится на базе `python:3.11-slim`:
* Запуск от непривилегированного пользователя `appuser` (UID 10001);
* Встроенный healthcheck выполняет опрос `GET /health`;
* Сервер запускается командой `uvicorn app.main:app --host 0.0.0.0 --port 8000`.

### 5.2. Локальный запуск через Docker Compose
Файл `docker-compose.yml` поднимает изолированное окружение:

```bash
cd "D:\Code\BSU\P4MI\Lab1\AI-Coach-backend"
docker compose config --quiet
docker compose up --build -d
```

* **`api`:** порт `8000` (FastAPI);
* **`db`:** порт `5432` (`postgres:16-alpine`). SQL-файлы `db/001_init.sql` и `db/002_seed.sql` монтируются в `/docker-entrypoint-initdb.d` и создают схему из 14 таблиц автоматически при первом старте. Данные хранятся в томе `pgdata`.

Проверка живости контейнеров:
```powershell
curl http://127.0.0.1:8000/health
# Ответ: {"status":"ok","version":"1.0.0"}
```

---

## 6. Непрерывная интеграция и контроль качества (CI/CD)

Файл `.github/workflows/ci.yml` содержит 4 взаимосвязанных этапа (jobs):

```mermaid
flowchart LR
  C["1. Contract<br/>(OpenAPI validator)"] --> D["4. Docker Build<br/>(Проверка сборки)"]
  T["2. Test & Swagger<br/>(pytest + coverage + export)"] --> S["3. SonarQube<br/>(Quality Gate)"]
  T --> D
  S --> D
```

### Этапы пайплайна:
1. **`contract`:** валидация YAML, уникальности `operationId` и отсутствия пустых схем скриптом `api-tests/validate_contract.py`.
2. **`test`:** запуск юнит-тестов `pytest` со сбором XML-отчёта покрытия (`coverage.xml`), а также **автоматическая генерация спецификации Swagger** (`scripts/export_openapi.py`) с сохранением артефакта `swagger-spec` (п. 11 методических указаний).
3. **`sonar`:** статический анализ кода SonarQube (`SonarSource/sonarqube-scan-action@v5`) с контролем прохождения Quality Gate по порогу покрытия и надежности.
4. **`docker`:** проверка синтаксиса `docker compose config` и тестовая сборка контейнера бэкенда `docker build`.

---

## 7. Развертывание в облачной среде и документация

### 7.1. Деплой бэкенда на Render.com
* Бэкенд развернут в виде Web Service из контейнера Docker;
* Конфигурация зафиксирована в `render.yaml`;
* Переменная `DATABASE_URL` подключена к управляемой облачной СУБД PostgreSQL (Neon / Supabase) с поддержкой SSL;
* Публичный эндпоинт проверки работоспособности:  
  `https://ai-fitness-coach-api.onrender.com/health` ➔ `200 OK`.

### 7.2. Публикация документации на GitHub Pages
Интерактивная документация API и архитектурные схемы опубликованы на GitHub Pages:
* Автоматическая сборка документации из артефакта `swagger-spec` с отображением через интерфейс Swagger UI / Redoc;
* Публичный адрес документации: `https://<organization>.github.io/AI-Coach/`.

---

## 8. Соответствие требованиям методических указаний (Задание 6)

| Пункт методички | Что требовалось                           | Где и как реализовано                                                                        |
| :-------------- | :---------------------------------------- | :------------------------------------------------------------------------------------------- |
| **п. 2**        | Ветки production и development            | Настроена схема Git Flow (`main`, `develop`, `feature/*`), правила Pull Request              |
| **п. 3, 4, 14** | Управление проектом, доска задач, команда | Доска GitHub Projects (`To do` ➔ `Done`), таблица распределения ролей и коммитов в разделе 4 |
| **п. 6**        | Автоматические тесты в CI                 | `pytest -q --cov=app --cov-report=xml` в job `test`                                          |
| **п. 7**        | PlantUML диаграмма инфраструктуры         | Диаграмма компонентов в разделе 1 и файл `docs/infra.puml`                                   |
| **п. 8, 9**     | Dockerfile, Compose, Hello World          | `Dockerfile` бэкенда, `docker-compose.yml` с PostgreSQL, эндпоинт `/health`                  |
| **п. 10**       | CI/CD в GitHub Actions                    | Полный пайплайн в `.github/workflows/ci.yml`                                                 |
| **п. 11**       | Генерация Swagger в CI                    | Шаг `export_openapi.py` и артефакт `swagger-spec` в job `test`                               |
| **п. 12**       | SonarQube качество кода                   | Job `sonar` с ожиданием `sonar.qualitygate.wait=true`                                        |
| **п. 13, 15**   | Развертывание в облаке                    | Развертывание Docker-образа на Render.com и облачной БД                                      |