# API проекта: маршруты и конечные точки (ЛР4)

**Проект:** AI-фитнес-ассистент (AI Fitness Coach).
**Задание 3:** спроектировать маршруты и конечные точки API, сопоставить их с вариантами использования.
**Контракт:** [`../AI-Coach-backend/openapi/openapi.yaml`](../AI-Coach-backend/openapi/openapi.yaml) (OpenAPI 3.0.3).
**Связанные файлы:** [[Лабораторная-4]], [[Требования API и реестр Use Cases (ЛР4)]], [[Логическая и физическая модель БД (ЛР4)]], [[Тестирование API и Mock-сервер (ЛР4)]], [[MCP-сервер (ЛР4)]].

---

## 1. Общие соглашения

| Параметр           | Значение                                                                                                   |
| ------------------ | ---------------------------------------------------------------------------------------------------------- |
| Базовый URL (dev)  | `http://localhost:8000`                                                                                    |
| Базовый URL (mock) | `http://localhost:4010`                                                                                    |
| Базовый URL (prod) | `https://api.ai-fitness.example`                                                                           |
| Формат             | JSON UTF-8 (`application/json`)                                                                            |
| Аутентификация     | `Authorization: Bearer <JWT>` (HS256, срок 7 дней)                                                         |
| Логин              | `application/x-www-form-urlencoded` (`username`, `password`) — совместимость с `OAuth2PasswordRequestForm` |
| Пагинация          | `skip` (≥ 0), `limit` (1…100); ответ содержит `Content-Range`                                              |
| Версионирование    | префикс `/api`; обратно совместимые изменения — без смены версии, ломающие — `/api/v2`                     |
| Идемпотентность    | `POST /api/workouts/feedback` — upsert по `workout_item_id`; остальные POST не идемпотентны                |
| Трассировка        | заголовок `X-Request-ID` (генерируется клиентом или сервером)                                              |
| Ошибки             | `{ "detail": "..." }`; для MCP — `{ "ok": false, "error": { "code", "message" } }`                         |

### 1.1. Коды ответов и их смысл

| Код | Смысл | Когда используется |
| --- | ----- | ------------------ |
| `200 OK` | успех | GET, PUT, POST без создания |
| `201 Created` | ресурс создан | регистрация, создание справочной записи |
| `202 Accepted` | запрос принят асинхронно | запрос сброса пароля (не раскрывает существование аккаунта) |
| `204 No Content` | успех без тела | удаление (альтернатива 200 с телом) |
| `400 Bad Request` | синтаксическая/логическая ошибка | дубликат e-mail, неверный токен сброса |
| `401 Unauthorized` | нет/истёк JWT | защищённые эндпоинты |
| `403 Forbidden` | нет прав | пользователь не `admin`; чужой элемент плана |
| `404 Not Found` | ресурс не найден | несуществующий id |
| `409 Conflict` | конфликт состояния | дубликат слова/ограничения |
| `422 Unprocessable Entity` | ошибка валидации Pydantic | пустые мышцы, duration вне 30–120, rating вне −1…10 |
| `429 Too Many Requests` | превышен лимит | `/api/users/*`, MCP-инструменты |
| `500 Internal Server Error` | непредвиденная ошибка | сбой БД/ML-сервиса |
| `503 Service Unavailable` | зависимость недоступна | PostgreSQL/ML недоступны |

### 1.2. Схема ошибки

```json
{
  "detail": "Время (20 мин) слишком короткое для 3 групп мышц. Увеличьте время."
}
```

Для ошибок валидации FastAPI возвращает массив:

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

---

## 2. Карта маршрутов

```mermaid
flowchart TB
  ROOT["/api"]

  ROOT --> USERS["/users"]
  ROOT --> WORKOUTS["/workouts"]
  ROOT --> EXERCISES["/exercises"]
  ROOT --> ADMIN["/admin"]

  USERS --> U1["POST /register"]
  USERS --> U2["POST /login"]
  USERS --> U3["GET /me"]
  USERS --> U4["POST /password-reset"]
  USERS --> U5["POST /password-reset/confirm"]

  WORKOUTS --> W1["GET /form-data"]
  WORKOUTS --> W2["POST /generate"]
  WORKOUTS --> W3["POST /feedback"]
  WORKOUTS --> W4["GET /history"]
  WORKOUTS --> W5["GET /stats"]
  WORKOUTS --> W6["GET /{workoutId}"]

  EXERCISES --> E1["GET /"]
  EXERCISES --> E2["GET /{exerciseId}"]

  ADMIN --> A1["/difficulty-words CRUD"]
  ADMIN --> A2["/injuries CRUD"]
  ADMIN --> A3["/settings CRUD"]
  ADMIN --> A4["/users"]
  ADMIN --> A5["/exercises"]
  ADMIN --> A6["GET /audit-log"]
  ADMIN --> A7["GET /stats"]

  HEALTH["GET /health"]
```

---

## 3. Таблица 1. Сущности системы → таблицы БД → маршруты

Таблица сопоставляет сущности логической модели (SQLAlchemy-модели `app/models/models.py` и отчёты ЛР1–ЛР3) с физическими таблицами PostgreSQL и маршрутами REST API, через которые сущность доступна клиенту. Все 14 таблиц физической модели из [[Логическая и физическая модель БД (ЛР4)]] сопоставлены; для четырёх из них отдельного ресурсного маршрута нет — это указано явно.

| Сущность | Таблица БД | Маршрут |
| -------- | ---------- | ------- |
| Пользователь (User) | `users` | `GET /api/users/me`; `GET /api/admin/users`; `GET /api/admin/users/{userId}`; `PUT /api/admin/users/{userId}` |
| Инвентарь (Equipment) | `equipment` | отдельного ресурса нет — значения читаются из `exercises.equipment` в `GET /api/workouts/form-data` |
| Ограничение здоровья (Injury) | `injuries` | `GET /api/workouts/form-data`; `GET /api/admin/injuries`; `POST /api/admin/injuries`; `GET /api/admin/injuries/{injuryId}`; `PUT /api/admin/injuries/{injuryId}`; `DELETE /api/admin/injuries/{injuryId}` |
| Инвентарь пользователя (UserEquipment) | `user_equipment` | отдельного маршрута нет — связь M:N, текущими эндпоинтами не используется |
| Ограничения пользователя (UserInjury) | `user_injuries` | отдельного маршрута нет — ограничения передаются в теле `POST /api/workouts/generate` и сохраняются в снимке анкеты |
| Упражнение (Exercise) | `exercises` | `GET /api/exercises`; `GET /api/exercises/{exerciseId}`; `GET /api/admin/exercises`; `GET /api/admin/exercises/{exerciseId}` |
| Сохранённая анкета (SavedPlan) | `saved_plans` | отдельного маршрута нет — сущность не используется; снимок анкеты пишется в `workout_history.plan_data` при `POST /api/workouts/generate` |
| История тренировок (WorkoutHistory) | `workout_history` | `GET /api/workouts/history`; `GET /api/workouts/{workoutId}`; `GET /api/workouts/stats` |
| Элемент плана (WorkoutItem) | `workout_items` | `GET /api/workouts/{workoutId}`; `POST /api/workouts/feedback` |
| Обратная связь (Feedback) | `feedback` | `POST /api/workouts/feedback` |
| Слово-модификатор сложности (DifficultyLevelWord) | `difficulty_level_words` | `GET /api/admin/difficulty-words`; `POST /api/admin/difficulty-words`; `GET /api/admin/difficulty-words/{wordId}`; `PUT /api/admin/difficulty-words/{wordId}`; `DELETE /api/admin/difficulty-words/{wordId}` |
| Настройки системы (SystemSettings) | `system_settings` | `GET /api/admin/settings`; `POST /api/admin/settings`; `GET /api/admin/settings/{settingId}`; `PUT /api/admin/settings/{settingId}`; `DELETE /api/admin/settings/{settingId}` |
| Токен сброса пароля (PasswordResetToken) | `password_reset_tokens` | `POST /api/users/password-reset`; `POST /api/users/password-reset/confirm` |
| Журнал действий агента (AgentAuditLog) | `agent_audit_log` | `GET /api/admin/audit-log` |

**Пояснения к таблице:**

- `SavedPlan` — внутренняя сущность: отдельного ресурсного маршрута нет, текущий код её не заполняет; снимок параметров анкеты хранится в `workout_history.plan_data`.
- `UserEquipment` и `UserInjury` — связующие таблицы M:N, объявлены в ORM, но эндпоинты их не читают и не пишут; инвентарь и ограничения передаются в теле запроса на генерацию.
- `equipment` — справочная таблица; API отдаёт не её содержимое, а различные значения `exercises.equipment`.
- `password_reset_tokens` и `agent_audit_log` добавлены в ЛР4: таблицы есть в [`../AI-Coach-backend/db/001_init.sql`](../AI-Coach-backend/db/001_init.sql), ORM-модели и эндпоинты пока не реализованы — маршруты описаны в OpenAPI (UC-25 и UC-23, статус «проектируется»).
- `Exercise` доступно в двух представлениях: публичный каталог (`/api/exercises`) и админский (`/api/admin/exercises`).

---

## 4. Таблица 2. Акторы → Use Cases → маршруты

Сопоставление действующих лиц и вариантов использования из [[Требования API и реестр Use Cases (ЛР4)]] с конечными точками REST API. `JWT Bearer` — обязательный заголовок `Authorization: Bearer <token>`; `JWT + admin` дополнительно требует `role = admin`.

| Актор | Use Case | Маршрут | HTTP-запрос | Аутентификация |
| ----- | -------- | ------- | ----------- | -------------- |
| Гость | UC-01. Зарегистрироваться | `/api/users/register` | `POST` | Нет |
| Гость | UC-02. Войти в систему | `/api/users/login` | `POST` | Нет (form-urlencoded, выдаёт JWT) |
| Гость | UC-25. Восстановить доступ | `/api/users/password-reset` | `POST` | Нет |
| Гость | UC-25. Восстановить доступ | `/api/users/password-reset/confirm` | `POST` | Нет (одноразовый токен в теле) |
| Пользователь | UC-03. Заполнить анкету | `/api/workouts/form-data` | `GET` | Нет |
| Пользователь | UC-03. Заполнить анкету (профиль) | `/api/users/me` | `GET` | JWT Bearer |
| Пользователь | UC-04. Сгенерировать план | `/api/workouts/generate` | `POST` | JWT Bearer |
| Пользователь | UC-05. Просмотреть план и объяснение | `/api/workouts/{workoutId}` | `GET` | JWT Bearer |
| Пользователь | UC-06. Выполнить тренировку | `/api/workouts/{workoutId}` | `GET` | JWT Bearer |
| Пользователь | UC-07. Оценить / заменить упражнение | `/api/workouts/feedback` | `POST` | JWT Bearer |
| Пользователь | UC-08. Просмотреть историю и статистику | `/api/workouts/history` | `GET` | JWT Bearer |
| Пользователь | UC-08. Просмотреть историю и статистику | `/api/workouts/stats` | `GET` | JWT Bearer |
| Пользователь | UC-09. Найти упражнение в каталоге | `/api/exercises` | `GET` | Нет |
| Пользователь | UC-09. Найти упражнение в каталоге | `/api/exercises/{exerciseId}` | `GET` | Нет |
| Администратор / методист | UC-14. Управлять справочником ограничений | `/api/admin/injuries` | `GET`, `POST` | JWT + admin |
| Администратор / методист | UC-14. Управлять справочником ограничений | `/api/admin/injuries/{injuryId}` | `GET`, `PUT`, `DELETE` | JWT + admin |
| Администратор / методист | UC-15. Управлять словами-модификаторами | `/api/admin/difficulty-words` | `GET`, `POST` | JWT + admin |
| Администратор / методист | UC-15. Управлять словами-модификаторами | `/api/admin/difficulty-words/{wordId}` | `GET`, `PUT`, `DELETE` | JWT + admin |
| Администратор / методист | UC-16. Настроить веса модели | `/api/admin/settings` | `GET`, `POST` | JWT + admin |
| Администратор / методист | UC-16. Настроить веса модели | `/api/admin/settings/{settingId}` | `GET`, `PUT`, `DELETE` | JWT + admin |
| Администратор / методист | UC-17. Управлять пользователями | `/api/admin/users` | `GET` | JWT + admin |
| Администратор / методист | UC-17. Управлять пользователями | `/api/admin/users/{userId}` | `GET`, `PUT` | JWT + admin |
| Администратор / методист | UC-09. Каталог (админ-представление) | `/api/admin/exercises` | `GET` | JWT + admin |
| Администратор / методист | UC-09. Каталог (админ-представление) | `/api/admin/exercises/{exerciseId}` | `GET` | JWT + admin |
| Администратор / методист | UC-18. Просмотреть статистику админки | `/api/admin/stats` | `GET` | JWT + admin |
| Администратор / методист | UC-23. Просмотреть журнал действий агента | `/api/admin/audit-log` | `GET` | JWT + admin |
| CI/CD, мониторинг | — (служебная проверка живости) | `/health` | `GET` | Нет |

### 4.1. Use Cases без REST-маршрута

Эти варианты использования не отображаются на отдельные эндпоинты REST API, поэтому вынесены отдельно.

| Актор | Use Case | Реализация | Аутентификация |
| ----- | -------- | ---------- | -------------- |
| Рекомендательный движок | UC-11. Проверить безопасность | `SafetyFilter` — include в `POST /api/workouts/generate` | не применимо (внутри процесса) |
| Рекомендательный движок | UC-12. Ранжировать упражнения | `RecommenderSystem` — include в `POST /api/workouts/generate` | не применимо (внутри процесса) |
| Рекомендательный движок | UC-13. Скомпоновать план по слотам | `TemplateEngine` — include в `POST /api/workouts/generate` | не применимо (внутри процесса) |
| AI-ассистент (MCP-клиент) | UC-19. Читать данные через MCP Resources | MCP Resources `profile://`, `catalog://`, `history://`, `guidelines://`, `settings://` | MCP-сессия |
| AI-ассистент (MCP-клиент) | UC-20. Сгенерировать план через MCP Tool | MCP Tool `generate_workout` | MCP-сессия |
| AI-ассистент (MCP-клиент) | UC-21. Передать обратную связь через MCP Tool | MCP Tools `submit_feedback`, `suggest_replacement` | MCP-сессия |
| AI-ассистент (MCP-клиент) | UC-22. Получить MCP Prompts | MCP Prompts `safe_workout_plan`, `explain_plan`, `progress_review`, `replace_exercise` | MCP-сессия |
| Разработчик / CI | UC-24. Получить контракт и mock-сервер | `openapi.yaml`, Prism, GitHub Actions | не требуется |
| Пользователь | UC-10. Оформить подписку | внешний платёжный API | внешняя система (вне границ ЛР4) |

### 4.2. Сводка по аутентификации

| Категория маршрутов | Требования | Примеры |
| ------------------- | ---------- | ------- |
| Публичные | `security: []` в OpenAPI, заголовок не нужен | `/health`, `/api/users/register`, `/api/users/login`, `/api/users/password-reset*`, `/api/workouts/form-data`, `/api/exercises*` |
| Только JWT | `Authorization: Bearer <JWT>` (HS256, `sub = email`, срок 7 дней) | `/api/users/me`, `/api/workouts/generate`, `/api/workouts/feedback`, `/api/workouts/history`, `/api/workouts/stats`, `/api/workouts/{workoutId}` |
| JWT + роль `admin` | JWT + проверка `role = admin` | все `/api/admin/*` |

Итого покрыто 25 вариантов использования: 16 отображены на REST-маршруты, 9 — на внутренние компоненты, MCP-примитивы, CI или внешнюю систему.

---

## 5. Реестр конечных точек

### 5.1. Служебные и аутентификация

| Метод | Путь | `operationId` | Назначение | Auth | Успех | Ошибки |
| ----- | ---- | ------------- | ---------- | ---- | ----- | ------ |
| GET | `/health` | `healthCheck` | проверка живости | — | 200 | — |
| POST | `/api/users/register` | `registerUser` | регистрация | — | 201 | 400, 422, 429 |
| POST | `/api/users/login` | `loginUser` | вход, выдача JWT | — | 200 | 401, 422, 429 |
| GET | `/api/users/me` | `getCurrentUser` | профиль текущего пользователя | Bearer | 200 | 401 |
| POST | `/api/users/password-reset` | `requestPasswordReset` | запрос сброса | — | 202 | 422, 429 |
| POST | `/api/users/password-reset/confirm` | `confirmPasswordReset` | подтверждение сброса | — | 200 | 400, 422, 429 |

### 5.2. Генерация, история и обратная связь

| Метод | Путь | `operationId` | Назначение | Auth | Успех | Ошибки |
| ----- | ---- | ------------- | ---------- | ---- | ----- | ------ |
| GET | `/api/workouts/form-data` | `getFormData` | справочники для анкеты | — | 200 | 500 |
| POST | `/api/workouts/generate` | `generateWorkout` | генерация плана | Bearer | 200 | 401, 422, 500 |
| POST | `/api/workouts/feedback` | `submitFeedback` | оценка/замена | Bearer | 200 | 401, 403, 404, 422 |
| GET | `/api/workouts/history` | `getWorkoutHistory` | история тренировок | Bearer | 200 | 401 |
| GET | `/api/workouts/stats` | `getWorkoutStats` | агрегированная статистика | Bearer | 200 | 401, 422 |
| GET | `/api/workouts/{workoutId}` | `getWorkoutById` | план и объяснение | Bearer | 200 | 401, 403, 404 |

### 5.3. Каталог упражнений

| Метод | Путь | `operationId` | Назначение | Auth | Успех | Ошибки |
| ----- | ---- | ------------- | ---------- | ---- | ----- | ------ |
| GET | `/api/exercises` | `searchExercises` | поиск и фасетные фильтры | — | 200 | 422 |
| GET | `/api/exercises/{exerciseId}` | `getExerciseById` | карточка упражнения | — | 200 | 404 |

### 5.4. Администрирование

| Метод | Путь | `operationId` | Назначение | Auth | Успех | Ошибки |
| ----- | ---- | ------------- | ---------- | ---- | ----- | ------ |
| GET | `/api/admin/difficulty-words` | `listDifficultyWords` | список слов | admin | 200 | 401, 403 |
| POST | `/api/admin/difficulty-words` | `createDifficultyWord` | создать слово | admin | 201 | 400, 401, 403, 409, 422 |
| GET | `/api/admin/difficulty-words/{wordId}` | `getDifficultyWord` | одно слово | admin | 200 | 401, 403, 404 |
| PUT | `/api/admin/difficulty-words/{wordId}` | `updateDifficultyWord` | изменить слово | admin | 200 | 401, 403, 404, 409, 422 |
| DELETE | `/api/admin/difficulty-words/{wordId}` | `deleteDifficultyWord` | удалить слово | admin | 200 | 401, 403, 404 |
| GET | `/api/admin/injuries` | `listInjuries` | список ограничений | admin | 200 | 401, 403 |
| POST | `/api/admin/injuries` | `createInjury` | создать ограничение | admin | 201 | 400, 401, 403, 409, 422 |
| GET | `/api/admin/injuries/{injuryId}` | `getInjury` | одно ограничение | admin | 200 | 401, 403, 404 |
| PUT | `/api/admin/injuries/{injuryId}` | `updateInjury` | изменить ограничение | admin | 200 | 401, 403, 404, 409, 422 |
| DELETE | `/api/admin/injuries/{injuryId}` | `deleteInjury` | удалить ограничение | admin | 200 | 401, 403, 404 |
| GET | `/api/admin/settings` | `listSettings` | профили весов | admin | 200 | 401, 403 |
| POST | `/api/admin/settings` | `createSettings` | создать профиль | admin | 201 | 400, 401, 403, 422 |
| GET | `/api/admin/settings/{settingId}` | `getSettings` | один профиль | admin | 200 | 401, 403, 404 |
| PUT | `/api/admin/settings/{settingId}` | `updateSettings` | изменить/активировать | admin | 200 | 401, 403, 404, 422 |
| DELETE | `/api/admin/settings/{settingId}` | `deleteSettings` | удалить профиль | admin | 200 | 401, 403, 404 |
| GET | `/api/admin/users` | `listUsers` | список пользователей | admin | 200 | 401, 403 |
| GET | `/api/admin/users/{userId}` | `getUser` | карточка пользователя | admin | 200 | 401, 403, 404 |
| PUT | `/api/admin/users/{userId}` | `updateUserRole` | изменить роль | admin | 200 | 401, 403, 404, 422 |
| GET | `/api/admin/exercises` | `listAdminExercises` | каталог для админки | admin | 200 | 401, 403 |
| GET | `/api/admin/exercises/{exerciseId}` | `getAdminExercise` | карточка для админки | admin | 200 | 401, 403, 404 |
| GET | `/api/admin/audit-log` | `listAuditLog` | журнал действий MCP | admin | 200 | 401, 403 |
| GET | `/api/admin/stats` | `getAdminStats` | статистика админки | admin | 200 | 401, 403 |

---

## 6. Сопоставление Use Case → конечная точка

Детализация Таблицы 2: для каждой связки указано примечание по реализации.

| UC | Конечная точка | Метод | Примечание |
| -- | -------------- | ----- | ---------- |
| UC-01 | `/api/users/register` | POST | создаёт пользователя с ролью `user` |
| UC-02 | `/api/users/login` | POST | form-urlencoded, возвращает JWT |
| UC-03 | `/api/workouts/form-data` | GET | мышцы, инвентарь, ограничения |
| UC-04 | `/api/workouts/generate` | POST | SafetyFilter + k-NN + TemplateEngine |
| UC-05 | `/api/workouts/{workoutId}` | GET | план + блок «Почему рекомендовано» |
| UC-06 | `/api/workouts/{workoutId}` | GET | тот же ресурс, мобильный кэширует |
| UC-07 | `/api/workouts/feedback` | POST | upsert, `rating = -1` → `is_skipped` |
| UC-08 | `/api/workouts/history`, `/api/workouts/stats` | GET | история и агрегаты |
| UC-09 | `/api/exercises`, `/api/exercises/{exerciseId}` | GET | поиск и карточка |
| UC-14 | `/api/admin/injuries` | GET/POST/PUT/DELETE | CRUD ограничений |
| UC-15 | `/api/admin/difficulty-words` | GET/POST/PUT/DELETE | CRUD слов |
| UC-16 | `/api/admin/settings` | GET/POST/PUT/DELETE | веса и активация профиля |
| UC-17 | `/api/admin/users` | GET/PUT | роли пользователей |
| UC-18 | `/api/admin/stats` | GET | агрегаты админки |
| UC-23 | `/api/admin/audit-log` | GET | журнал MCP |
| UC-25 | `/api/users/password-reset*` | POST | запрос и подтверждение |

---

## 7. Тела запросов и ответов (ключевые операции)

### 7.1. `POST /api/users/register`

**Запрос:**

```json
{
  "name": "Анна",
  "email": "anna@example.com",
  "password": "Password123!"
}
```

**Ответ 201:**

```json
{
  "id": 1,
  "name": "Анна",
  "email": "anna@example.com",
  "role": "user",
  "level": null
}
```

**Ошибки:** `400` — e-mail уже существует; `422` — неверный e-mail/короткий пароль; `429` — слишком много попыток.

### 7.2. `POST /api/users/login`

**Запрос** (`application/x-www-form-urlencoded`): `username=anna@example.com&password=Password123!`

**Ответ 200:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Ошибки:** `401` — неверный e-mail/пароль; `422` — отсутствуют поля.

### 7.3. `POST /api/workouts/generate`

**Запрос:**

```json
{
  "target_muscles": ["Quadriceps", "Glutes"],
  "duration": 45,
  "user_level_str": "Intermediate",
  "equipment": ["Body Only", "Dumbbell"],
  "injuries": ["Spine (Позвоночник)"]
}
```

**Ответ 200:**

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

**Ошибки:** `401` — нет токена; `422` — пустые мышцы/duration вне 30–120; `500` — пустая БД.

### 7.4. `POST /api/workouts/feedback`

**Запрос:**

```json
{
  "workout_item_id": 101,
  "rating": 8,
  "difficulty": "normal"
}
```

**Ответ 200:**

```json
{ "success": true }
```

**Ошибки:** `401`; `403` — элемент принадлежит другому пользователю; `404` — элемент не найден; `422` — rating вне −1…10.

### 7.5. `PUT /api/admin/settings/{settingId}`

**Запрос:**

```json
{
  "name": "Профиль для зала",
  "weight_body": 0.7,
  "weight_equip": 0.2,
  "weight_level": 0.5,
  "is_active": true
}
```

**Ответ 200:** объект настроек с `id`. **Ошибки:** `401`, `403`, `404`, `422` (отрицательные веса).

### 7.6. `PUT /api/admin/users/{userId}`

**Запрос:**

```json
{ "role": "admin" }
```

**Ответ 200:** объект пользователя. **Ошибки:** `401`, `403`, `404`, `422` (роль вне `user/admin`).

---

## 8. Диаграммы последовательности

### 8.1. Регистрация, вход и защищённый запрос

```mermaid
sequenceDiagram
  autonumber
  actor G as Гость
  participant C as Клиент
  participant API as FastAPI
  participant DB as PostgreSQL
  G->>C: Ввод имени, e-mail, пароля
  C->>API: POST /api/users/register
  API->>DB: SELECT users WHERE email = ?
  alt e-mail свободен
    API->>DB: INSERT users (bcrypt hash)
    API-->>C: 201 UserOut
  else e-mail занят
    API-->>C: 400 detail
  end
  C->>API: POST /api/users/login (form)
  API->>DB: SELECT users WHERE email = ?
  API->>API: verify_password + create_access_token
  API-->>C: 200 {access_token, token_type}
  C->>API: GET /api/users/me (Bearer)
  API->>API: decode JWT
  API->>DB: SELECT users WHERE email = sub
  API-->>C: 200 UserOut
```

### 8.2. Генерация плана

```mermaid
sequenceDiagram
  autonumber
  actor U as Пользователь
  participant C as Клиент
  participant API as FastAPI
  participant DB as PostgreSQL
  participant SF as SafetyFilter
  participant RS as RecommenderSystem
  participant TE as TemplateEngine
  U->>C: Мышцы, время, уровень, инвентарь, ограничения
  C->>API: POST /api/workouts/generate (Bearer)
  API->>API: Валидация Pydantic
  API->>DB: SELECT exercises + injuries + active settings
  API->>SF: filter_data(equipment, injuries)
  SF-->>API: Безопасная выборка
  API->>TE: generate_workout(muscles, duration, level)
  TE->>RS: get_recommendations (k-NN, cosine)
  RS-->>TE: Ранжированные упражнения
  TE-->>API: План + заминка
  API->>DB: INSERT workout_history, workout_items
  API-->>C: 200 WorkoutResponse
  C-->>U: План и «Почему рекомендовано»
```

### 8.3. Обратная связь

```mermaid
sequenceDiagram
  autonumber
  actor U as Пользователь
  participant C as Клиент
  participant API as FastAPI
  participant DB as PostgreSQL
  U->>C: Оценка 1–10 или «Заменить»
  C->>API: POST /api/workouts/feedback
  API->>DB: SELECT feedback WHERE workout_item_id = ?
  alt Оценка уже есть
    API->>DB: UPDATE feedback
  else Оценки нет
    API->>DB: INSERT feedback
  end
  alt rating = -1
    API->>DB: UPDATE workout_items SET is_skipped = true
  end
  API-->>C: 200 {success: true}
```

### 8.4. Администрирование справочника

```mermaid
sequenceDiagram
  autonumber
  actor A as Администратор
  participant C as Админ-панель
  participant API as FastAPI
  participant DB as PostgreSQL
  A->>C: Открыть «Ограничения»
  C->>API: GET /api/admin/injuries?skip=0&limit=50
  API->>API: Проверка роли admin
  API->>DB: SELECT injuries LIMIT/OFFSET
  API-->>C: 200 [] + Content-Range
  A->>C: Создать «Кифоз» → Spine_Load
  C->>API: POST /api/admin/injuries
  API->>DB: INSERT injuries
  API-->>C: 201 InjuryOut
  Note over API,DB: Изменение применяется при следующей генерации без перезапуска
```

---

## 9. Безопасность и ограничения

| Механизм | Реализация | Проверка |
| -------- | ---------- | -------- |
| Аутентификация | JWT HS256, `sub = email`, срок 7 дней | интеграционный тест |
| Пароли | bcrypt, не менее 8 символов | валидация Pydantic |
| Авторизация | роль `admin` для `/api/admin/*`; проверка владельца элемента плана | тесты 403 |
| CORS | разрешённые origin клиентов, `Content-Range` в `expose_headers` | конфигурация |
| Ограничение нагрузки | 429 на `/api/users/*` и MCP-инструменты | тест лимитера |
| Секреты | `.env`, не логируются; аудит маскирует payload | ревизия |
| Валидация | Pydantic-схемы, `CHECK` в БД | 422-тесты |
| MCP | отдельный слой; не возвращает `password_hash` | тесты ресурсов |

---

## 10. Правила изменения контракта

1. Любое изменение пути, тела или кода ответа отражается в `openapi.yaml` и в этом документе.
2. Новый `operationId` уникален и используется в тестах и трассируемости.
3. Для каждого POST/PUT обязательны `requestBody` с примером и перечень кодов ответов.
4. Ломающие изменения — только через `/api/v2` и период поддержки старой версии ≥ 1 релиз.
5. CI проверяет спецификацию скриптом `api-tests/validate_contract.py`; расхождение с контрактом блокирует merge.

---

**Связанные файлы:** [[Лабораторная-4]] · [[Требования API и реестр Use Cases (ЛР4)]] · [[Логическая и физическая модель БД (ЛР4)]] · [[Тестирование API и Mock-сервер (ЛР4)]] · [[MCP-сервер (ЛР4)]]
