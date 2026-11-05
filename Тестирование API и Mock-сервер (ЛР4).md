# Тестирование API и Mock-сервер (ЛР4)

**Проект:** AI-фитнес-ассистент (AI Fitness Coach).
**Задание 4:** реализовать запросы и протестировать спецификацию с помощью mock-сервера.
**Инструменты:** OpenAPI 3.0.3, [Prism CLI](https://github.com/stoplightio/prism) 5.x, Swagger UI / SwaggerHub (альтернатива), Python 3.11.
**Связанные файлы:** [[Лабораторная-4]], [[API проекта (ЛР4)]], [[Требования API и реестр Use Cases (ЛР4)]], [`../AI-Coach-backend/openapi/openapi.yaml`](../AI-Coach-backend/openapi/openapi.yaml), [`../AI-Coach-backend/api-tests/requests.http`](../AI-Coach-backend/api-tests/requests.http), [`../AI-Coach-backend/api-tests/smoke-test.py`](../AI-Coach-backend/api-tests/smoke-test.py).

---

## 1. Что тестируется

| Объект | Проверка |
| ------ | -------- |
| `openapi.yaml` | синтаксис YAML, OpenAPI 3.0.3, уникальность `operationId`, разрешимость `$ref` |
| Mock-сервер Prism | маршруты, коды ответов, примеры тел, валидация запросов |
| POST/PUT | наличие `requestBody`, примеры, коды 200/201/400/401/403/404/409/422 |
| Негативные сценарии | пустые мышцы, `duration` вне 30–120, отсутствие токена |
| Контракт | соответствие путям и `operationId` из [[API проекта (ЛР4)]] |

### 1.1. Соответствие требованию и выбор инструмента

Используется **Prism CLI 5.x**: он работает напрямую с OpenAPI 3.0.3, поднимает все 36 операций из `openapi.yaml`, валидирует запросы по схемам и возвращает примеры ответов. Альтернативы из §2.2–2.3 (Swagger UI, SwaggerHub Auto Mocking) дают тот же результат, но Prism удобнее для CI: запускается одной командой и не требует импорта контракта вручную. Ограничения Prism перечислены в §7.

**Не тестируется mock-сервером:** реальная бизнес-логика (SafetyFilter, k-NN, запись в PostgreSQL), JWT-подпись, роли. Для этого предусмотрены интеграционные тесты реального backend (см. Задание 6, CI).

---

## 2. Запуск mock-сервера

### 2.1. Prism CLI

```bash
# из корня репозитория AI-Coach-backend
npx --yes @stoplight/prism-cli@5 mock openapi/openapi.yaml -p 4010 --host 127.0.0.1
```

Ожидаемый вывод:

```text
[CLI] ...  awaiting  Starting Prism…
[CLI] i  info      GET        http://127.0.0.1:4010/health
...
[CLI] ►  start     Prism is listening on http://127.0.0.1:4010
```

### 2.2. Swagger UI (альтернатива)

```bash
docker run --rm -p 8080:8080 \
  -e SWAGGER_JSON=/spec/openapi.yaml \
  -v "%CD%/openapi:/spec" \
  swaggerapi/swagger-ui
```

Открыть `http://localhost:8080` — интерфейс покажет все 36 операций и примеры.

### 2.3. SwaggerHub (альтернатива)

1. Создать аккаунт на <https://app.swaggerhub.com>.
2. **Create New API** → **Import** → выбрать `openapi.yaml`.
3. Включить **Auto Mocking**.
4. Проверить запросы через вкладку **Try it out**.

---

## 3. Автоматический smoke-тест

```bash
# из корня репозитория AI-Coach-backend
python api-tests/smoke-test.py
# или
powershell -ExecutionPolicy Bypass -File api-tests/smoke-test.ps1
```

Скрипт проверяет 14 сценариев и завершается с кодом `1`, если хотя бы один тест не прошёл (удобно для CI).

### 3.1. Результат прогона (Prism, 2026-10-26)

```text
Base URL: http://localhost:4010
[PASS] GET    /health                                       health                 -> 200 (expected 200)
[PASS] GET    /api/workouts/form-data                       form-data              -> 200 (expected 200)
[PASS] POST   /api/users/register                           register               -> 201 (expected 201)
[PASS] POST   /api/users/login                              login                  -> 200 (expected 200)
[PASS] GET    /api/users/me                                 me                     -> 200 (expected 200)
[PASS] POST   /api/workouts/generate                        generate               -> 200 (expected 200)
[PASS] POST   /api/workouts/feedback                        feedback               -> 200 (expected 200)
[PASS] GET    /api/workouts/history?skip=0&limit=10         history                -> 200 (expected 200)
[PASS] GET    /api/exercises?body_part=Quadriceps&limit=5   catalog                -> 200 (expected 200)
[PASS] GET    /api/admin/injuries                           admin-injuries         -> 200 (expected 200)
[PASS] POST   /api/admin/injuries                           admin-create-injury    -> 201 (expected 201)
[PASS] PUT    /api/admin/settings/1                         admin-settings         -> 200 (expected 200)
[PASS] GET    /api/admin/audit-log?limit=20                 admin-audit            -> 200 (expected 200)
[PASS] POST   /api/workouts/generate                        invalid-generate       -> 422 (expected 422)

Итого: PASS=14, FAIL=0
```

---

## 4. Матрица тест-кейсов

| № | Use Case | Метод и путь | Вход | Ожидаемый код | Факт | Статус |
| - | -------- | ------------ | ---- | ------------- | ---- | ------ |
| TC-01 | — | `GET /health` | — | 200 | 200 | ✅ |
| TC-02 | UC-03 | `GET /api/workouts/form-data` | — | 200 | 200 | ✅ |
| TC-03 | UC-01 | `POST /api/users/register` | `UserCreate` | 201 | 201 | ✅ |
| TC-04 | UC-02 | `POST /api/users/login` | form-urlencoded | 200 | 200 | ✅ |
| TC-05 | UC-02 | `GET /api/users/me` | Bearer | 200 | 200 | ✅ |
| TC-06 | UC-04 | `POST /api/workouts/generate` | `GenerateWorkoutRequest` | 200 | 200 | ✅ |
| TC-07 | UC-07 | `POST /api/workouts/feedback` | `FeedbackCreate` | 200 | 200 | ✅ |
| TC-08 | UC-08 | `GET /api/workouts/history` | `skip`, `limit` | 200 | 200 | ✅ |
| TC-09 | UC-09 | `GET /api/exercises` | `body_part`, `limit` | 200 | 200 | ✅ |
| TC-10 | UC-14 | `GET /api/admin/injuries` | Bearer | 200 | 200 | ✅ |
| TC-11 | UC-14 | `POST /api/admin/injuries` | `InjuryInput` | 201 | 201 | ✅ |
| TC-12 | UC-16 | `PUT /api/admin/settings/{id}` | `SystemSettingsInput` | 200 | 200 | ✅ |
| TC-13 | UC-23 | `GET /api/admin/audit-log` | `limit` | 200 | 200 | ✅ |
| TC-14 | UC-04 | `POST /api/workouts/generate` | пустые мышцы, duration=20 | 422 | 422 | ✅ |

Колонка «Факт» — фактический HTTP-код, полученный от Prism. Тело ответа не сравнивалось: Prism отдаёт `example` из спецификации, поэтому проверка тела имела бы смысл только против реального backend.

---

## 5. Примеры запросов и ответов mock-сервера (Prism)

> Все тела ответов ниже — значения `example` из [`../AI-Coach-backend/openapi/openapi.yaml`](../AI-Coach-backend/openapi/openapi.yaml), которые Prism возвращает без вычислений. Это проверка формы ответа и контракта, а не результата работы SafetyFilter, k-NN или PostgreSQL. Реальные значения появляются только при запуске FastAPI с БД.

### 5.1. `GET /health`

```bash
curl -s http://localhost:4010/health
```

```json
{"status":"ok","version":"1.0.0"}
```

### 5.2. `GET /api/workouts/form-data`

```bash
curl -s http://localhost:4010/api/workouts/form-data
```

```json
{
  "muscles": ["Chest", "Back", "Quadriceps", "Hamstrings", "Glutes", "Core"],
  "equipment": ["Barbell", "Body Only", "Cable", "Dumbbell", "Machine"],
  "injuries": ["Knee (Колени)", "Shoulder (Плечи)", "Spine (Позвоночник)"]
}
```

### 5.3. `POST /api/users/register` → 201

```bash
curl -s -X POST http://localhost:4010/api/users/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Анна","email":"anna@example.com","password":"Password123!"}'
```

```json
{
  "id": 1,
  "name": "Анна",
  "email": "anna@example.com",
  "role": "user",
  "level": null
}
```

### 5.4. `POST /api/users/login` → 200

```bash
curl -s -X POST http://localhost:4010/api/users/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  --data-urlencode "username=anna@example.com" \
  --data-urlencode "password=Password123!"
```

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 5.5. `POST /api/workouts/generate` → 200 (пример сокращён)

> В спецификации в `plan` два элемента — `id: 101` и `id: 102` («Ягодичный мост»); ниже оставлен один для краткости.

```bash
curl -s -X POST http://localhost:4010/api/workouts/generate \
  -H "Authorization: Bearer <JWT>" \
  -H "Content-Type: application/json" \
  -d '{
    "target_muscles": ["Quadriceps", "Glutes"],
    "duration": 45,
    "user_level_str": "Intermediate",
    "equipment": ["Body Only", "Dumbbell"],
    "injuries": ["Spine (Позвоночник)"]
  }'
```

```json
{
  "error": false,
  "message": null,
  "plan": [
    {
      "id": 101,
      "title": "Приседания с собственным весом",
      "desc": "Базовое упражнение для ног",
      "body_part": "Quadriceps",
      "equipment": "Body Only",
      "type": "Strength",
      "slot_type": "Базовое (Compound)"
    }
  ],
  "cooldown": [
    {
      "id": 501,
      "title": "Растяжка квадрицепса",
      "desc": "Спокойное растяжение",
      "body_part": "Quadriceps",
      "equipment": "Body Only",
      "type": "Stretching",
      "slot_type": "Растяжка (Cool-down)"
    }
  ]
}
```

### 5.6. `POST /api/workouts/feedback` → 200

```bash
curl -s -X POST http://localhost:4010/api/workouts/feedback \
  -H "Authorization: Bearer <JWT>" \
  -H "Content-Type: application/json" \
  -d '{"workout_item_id":101,"rating":8,"difficulty":"normal"}'
```

```json
{"success":true}
```

### 5.7. Негативный тест: `POST /api/workouts/generate` → 422

```bash
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:4010/api/workouts/generate \
  -H "Content-Type: application/json" \
  -d '{"target_muscles":[],"duration":20,"user_level_str":"Beginner"}'
```

```text
422
```

**Ответ Prism** — пример из `components.responses.UnprocessableEntity`:

```json
{
  "detail": [
    {
      "loc": ["body", "duration"],
      "msg": "ensure this value is greater than or equal to 30",
      "type": "value_error.number.not_ge"
    }
  ]
}
```

**Ответ реального FastAPI** (для сравнения; Prism его не генерирует) — тот же массив, но собранный Pydantic при валидации запроса. Структура совпадает, потому что пример в спецификации сделан по формату FastAPI.

---

## 6. Проверка контракта

### 6.1. YAML и OpenAPI

```bash
cd "D:\Code\BSU\P4MI\Lab1\AI-Coach-backend"
python -c "import yaml; yaml.safe_load(open('openapi/openapi.yaml', encoding='utf-8')); print('YAML OK')"
python -m openapi_spec_validator openapi/openapi.yaml
```

Ожидаемый результат:

```text
YAML OK
OpenAPI valid
```

### 6.2. Уникальность `operationId` и `$ref`

Скрипт [`../AI-Coach-backend/api-tests/validate_contract.py`](../AI-Coach-backend/api-tests/validate_contract.py) проверяет:

- 26 путей и 36 операций;
- уникальность всех `operationId`;
- отсутствие «висячих» `$ref`;
- наличие `requestBody` у POST/PUT;
- наличие хотя бы одного успешного ответа.

```bash
cd "D:\Code\BSU\P4MI\Lab1\AI-Coach-backend"
python api-tests/validate_contract.py
```

```text
paths=26 operations=36 unique_operation_ids=True refs=53 missing_refs=0
POST/PUT without requestBody: []
OpenAPI contract checks passed
```

### 6.3. Проверка контракта в CI

В [`../AI-Coach-backend/.github/workflows/ci.yml`](../AI-Coach-backend/.github/workflows/ci.yml) job `contract` устанавливает `pyyaml` и `openapi-spec-validator`, затем запускает:

```yaml
- name: Проверить контракт
  run: python api-tests/validate_contract.py
```

Job `docker` зависит от `contract` и `test`: если контракт или тесты упали, образ не собирается.

---

## 7. Ограничения mock-сервера и переход к реальному backend

| Ограничение Prism | Как проверяется в проекте |
| ----------------- | ------------------------- |
| Не проверяет JWT-подпись | интеграционные тесты FastAPI с реальным токеном |
| Не выполняет SafetyFilter | тесты `SafetyFilter` и MCP-ядра |
| Не сохраняет данные | тесты PostgreSQL/тестовой БД |
| Возвращает примеры, а не расчёт | сквозной тест `POST /generate` на backend |
| Не проверяет роль `admin` | тесты 403 на `/api/admin/*` |

**Команда для проверки реального backend:**

```bash
cd "D:\Code\BSU\P4MI\Lab1\AI-Coach-backend"
python api-tests/smoke-test.py --base-url http://localhost:8000
```

> Для защищённых эндпоинтов в реальном backend скрипт использует фиктивный JWT. Перед запуском замените `TOKEN` в `smoke-test.py` на токен, полученный через `/api/users/login`.

---

## 8. Выводы по Заданию 4

1. Спецификация OpenAPI 3.0.3 валидна, содержит 26 путей и 36 операций с уникальными `operationId`.
2. Все 14 smoke-тестов на Prism прошли; положительные и негативные сценарии возвращают ожидаемые коды.
3. Для каждого POST/PUT определены тело запроса, пример и коды ответов (200/201/400/401/403/404/409/422/429/500).
4. Mock-сервер позволяет разрабатывать веб- и мобильный клиенты до готовности backend; ограничения mock закрываются интеграционными тестами и CI.

---

**Связанные файлы:** [[Лабораторная-4]] · [[API проекта (ЛР4)]] · [[Требования API и реестр Use Cases (ЛР4)]] · [[MCP-сервер (ЛР4)]] · [`../AI-Coach-backend/docs/infra.md`](../AI-Coach-backend/docs/infra.md)
