# Проверка MCP-сервера на PostgreSQL (ЛР8)

**Дата проверки:** 23.12.2026  
**Сервер:** `AI-Coach-backend/mcp_server` (FastMCP, `core.py` + `server.py`)  
**БД:** PostgreSQL проекта (14 таблиц, seed, 2909 упражнений)  
**Протокол:** MCP (`mcp 1.30.0`), транспорты `streamable-http` (порт 8001) и `stdio`

Страница фиксирует фактическую проверку MCP-сервера на PostgreSQL через официальный MCP Inspector CLI и официальный Python MCP-клиент. Команды приведены в сокращённом виде; сырые ответы сохранены в каталоге [`evidence/`](evidence/). Первичная проверка выполнялась при недоступном Docker daemon на локальном PostgreSQL 17; после запуска Docker дополнительно проверен полный стек `db + api + mcp` из `docker-compose.yml` (раздел 7.1, [`evidence/docker/`](evidence/docker/)).

---

## 1. Окружение и запуск

Docker daemon на машине проверки был недоступен (`docker version` не смог подключиться к `dockerDesktopLinuxEngine`), поэтому стек `db + api + mcp` из `docker-compose.yml` не поднимался. Вместо этого использован локальный PostgreSQL 17: создан отдельный временный кластер на `127.0.0.1:55433`, в нём база `ai_coach`, применены миграции Alembic, выполнен seed (администратор и тестовый пользователь) и импорт 2909 упражнений.

Подробности окружения: [`evidence/environment.txt`](evidence/environment.txt).

```powershell
cd AI-Coach-backend

# отдельный временный кластер PostgreSQL 17 (trust, порт 55433)
initdb -D <temp-pgdata> -U postgres -A trust -E UTF8
pg_ctl -D <temp-pgdata> -o "-p 55433 -h 127.0.0.1" -w start
createdb -h 127.0.0.1 -p 55433 -U postgres ai_coach

$env:DATABASE_URL = "postgresql+pg8000://postgres@127.0.0.1:55433/ai_coach"
$env:SEED_ADMIN_PASSWORD = "<из .env>"
$env:SEED_USER_PASSWORD  = "<из .env>"
python -m alembic upgrade head
python scripts/seed_db.py
python scripts/import_csv.py --if-empty

# REST API на 8000
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# MCP streamable-http на 8001
$env:MCP_TRANSPORT = "http"; $env:MCP_HOST = "127.0.0.1"; $env:MCP_PORT = "8001"
python -m mcp_server.server
```

Проверка живости REST API: `GET /health` → `{"status":"ok","version":"1.0.0"}`, `GET /health/db` → `{"status":"ok","database":"ok"}`.  
Проверка MCP-порта: `http://127.0.0.1:8001/mcp` принимает запросы streamable-http; в логе сервера — `StreamableHTTP session manager started`.

---

## 2. Список примитивов MCP

Команды MCP Inspector CLI (выполнялись через `cmd /c`, чтобы корректно передать кавычки в JSON-аргументах):

```powershell
npx --yes @modelcontextprotocol/inspector --cli --transport http `
  --server-url http://127.0.0.1:8001/mcp --method tools/list
npx --yes @modelcontextprotocol/inspector --cli --transport http `
  --server-url http://127.0.0.1:8001/mcp --method resources/list
npx --yes @modelcontextprotocol/inspector --cli --transport http `
  --server-url http://127.0.0.1:8001/mcp --method resources/templates/list
npx --yes @modelcontextprotocol/inspector --cli --transport http `
  --server-url http://127.0.0.1:8001/mcp --method prompts/list
```

| Примитив | Количество | Состав | Сырой ответ |
| --- | --- | --- | --- |
| Tools | 4 | `request_safe_workout_plan`, `find_exercise_replacement`, `log_coaching_feedback`, `register_injury_constraint` | [`inspector_tools_list.json`](evidence/inspector_tools_list.json) |
| Resources (статические) | 1 | `guidelines://safety-rules` | [`inspector_resources_list.json`](evidence/inspector_resources_list.json) |
| Resource templates | 2 | `profile://user/{user_id}`, `history://user/{user_id}/recent-sessions` | [`inspector_resources_templates_list.json`](evidence/inspector_resources_templates_list.json) |
| Prompts | 3 | `workout_consultation`, `exercise_troubleshooting`, `post_workout_debrief` | [`inspector_prompts_list.json`](evidence/inspector_prompts_list.json) |

Итого: **4 tool, 3 resource (1 статический + 2 шаблона), 3 prompt** — соответствует README backend.

---

## 3. Вызовы инструментов (4/4)

Все вызовы выполнены через MCP Inspector CLI над streamable-http `http://127.0.0.1:8001/mcp` на тестовом пользователе `user@example.com` (`user_id=2`, Анна, `Beginner`, инвентарь `Body Only`/`Dumbbell`/`Bands`, ограничение `Spine (Позвоночник)`).

| Tool | Аргументы | Результат | Сырой ответ |
| --- | --- | --- | --- |
| `request_safe_workout_plan` | `user_id=2`, `target_muscles=["Quadriceps","Glutes"]`, `duration=45` | `ok: true`; `workout_id: 1`; `safety.applied_injuries: ["Spine (Позвоночник)"]`; `blocked_flags: ["Spine_Load"]`; `excluded_count: 245`; 7 слотов (6 основных + заминка), у каждого `safety_verified: true` и XAI-обоснование | [`inspector_call_generate.json`](evidence/inspector_call_generate.json) |
| `find_exercise_replacement` | `user_id=2`, `workout_item_id=2`, `reason="Discomfort"` | `ok: true`; `original_exercise: "Square Hop"` → `replacement_exercise: "Alternate Leg Diagonal Bound"` (та же мышца `Quadriceps`, `Body Only`, XAI замены) | [`inspector_call_replace.json`](evidence/inspector_call_replace.json) |
| `log_coaching_feedback` | `user_id=2`, `workout_item_id=3`, `perceived_effort=8`, `comment="Good session"` | `ok: true`; `success: true`, `rating: 8`, `is_skipped: false`, `message: "Оценка сохранена"` | [`inspector_call_feedback.json`](evidence/inspector_call_feedback.json) |
| `register_injury_constraint` | `user_id=2`, `injury_name="Knee (Колени)"` | `ok: true`; `registered_injury: "Knee (Колени)"`, `safety_flag: "Knee_Load"`; ограничение добавлено в профиль | [`inspector_call_injury.json`](evidence/inspector_call_injury.json) |

Дополнительно проверена ошибка валидации: `log_coaching_feedback` с `perceived_effort=11` вернул конверт `{"ok": false, "error": {"code": "VALIDATION_ERROR", ...}}` и запись `status="error"` в аудите — [`inspector_call_feedback_error.json`](evidence/inspector_call_feedback_error.json).

Пример фрагмента ответа `request_safe_workout_plan`:

```json
{
  "ok": true,
  "data": {
    "workout_id": 1,
    "user": "Анна",
    "applied_safety_constraints": ["Spine (Позвоночник)"],
    "blocked_load_flags": ["Spine_Load"],
    "safety": {
      "applied_injuries": ["Spine (Позвоночник)"],
      "blocked_flags": ["Spine_Load"],
      "excluded_count": 245,
      "safety_guarantee": "0% противопоказанных упражнений в плане"
    },
    "plan_summary": {"total_slots": 7, "estimated_duration": 45}
  }
}
```

---

## 4. Чтение ресурсов (3/3)

| Resource | Команда | Результат | Сырой ответ |
| --- | --- | --- | --- |
| `profile://user/2` | `--method resources/read --uri profile://user/2` | профиль Анны: `level: Beginner`, инвентарь `Body Only/Dumbbell/Bands`, активные ограничения `Knee_Load` и `Spine_Load`; пароля/хеша в ответе нет | [`inspector_res_profile.json`](evidence/inspector_res_profile.json) |
| `guidelines://safety-rules` | `--method resources/read --uri guidelines://safety-rules` | `rules_version: 1.0`, матрица `injury_flag_matrix` для трёх ограничений (`Knee`, `Spine`, `Shoulder`), `agent_instructions` | [`inspector_res_guidelines.json`](evidence/inspector_res_guidelines.json) |
| `history://user/2/recent-sessions` | `--method resources/read --uri history://user/2/recent-sessions` | последние тренировки пользователя: `workout_id: 1`, `duration: 45`, мышцы `Quadriceps`, `Glutes`, состав слотов с оценками/пропусками | [`inspector_res_history.json`](evidence/inspector_res_history.json) |

---

## 5. Промпты (3/3)

| Prompt | Аргументы | Результат | Сырой ответ |
| --- | --- | --- | --- |
| `workout_consultation` | `user_id=2`, `target_muscles="Quadriceps, Glutes"`, `duration=45` | отрендерен сценарий предтренировочного брифинга со ссылками на `profile://user/2`, `guidelines://safety-rules` и вызов `request_safe_workout_plan` | [`inspector_prompt_consult.json`](evidence/inspector_prompt_consult.json) |
| `exercise_troubleshooting` | `user_id=2`, `workout_item_id=2`, `discomfort_description="Discomfort in knee"` | сценарий адаптации упражнения: прекратить подход через боль, вызвать `find_exercise_replacement`, объяснить технику | [`inspector_prompt_trouble.json`](evidence/inspector_prompt_trouble.json) |
| `post_workout_debrief` | `user_id=2`, `workout_id=1` | сценарий опроса после тренировки (RPE 1–10, боль/дискомфорт) и вызов `log_coaching_feedback` | [`inspector_prompt_debrief.json`](evidence/inspector_prompt_debrief.json) |

---

## 6. Проверка stdio-транспорта

Официальный Python MCP-клиент (`mcp.client.stdio` + `ClientSession`) запустил сервер как дочерний процесс `python -m mcp_server.server` (stdio) и подтвердил:

- `initialize` → `serverInfo: ai-fitness-coach 1.30.0`;
- `tools/list` → 4 инструмента;
- `resources/list` → `guidelines://safety-rules`;
- `resources/templates/list` → `profile://user/{user_id}`, `history://user/{user_id}/recent-sessions`;
- `prompts/list` → 3 промпта;
- `resources/read guidelines://safety-rules` → матрица ограничений из БД;
- `prompts/get post_workout_debrief` → отрендеренный текст промпта.

Скрипт и вывод: [`evidence/mcp_stdio_client.py`](evidence/mcp_stdio_client.py), [`evidence/mcp_stdio_client.txt`](evidence/mcp_stdio_client.txt).  
Также успешно выполнен `MCP Inspector CLI` в stdio-режиме: `--cli ".\.venv\Scripts\python.exe -m mcp_server.server" --method tools/list` → 4 инструмента ([`evidence/inspector_tools.json`](evidence/inspector_tools.json)).

---

## 7. Аудит и маскирование секретов

После 4 вызовов tools, 3 чтений resources и одного ошибочного вызова в таблице `agent_audit_log` появились 8 записей MCP (`actor = "mcp-agent"`): 7 со статусом `success`, 1 — `error` (валидация `perceived_effort=11`). Полный дамп: [`evidence/audit_rows.txt`](evidence/audit_rows.txt).

| id | actor | action | status | payload (сокращённо) |
| --- | --- | --- | --- | --- |
| 1 | `mcp-agent` | `request_safe_workout_plan` | success | `{"user_id": 2, "duration": 45, "target_muscles": ["Quadriceps","Glutes"]}` |
| 2 | `mcp-agent` | `find_exercise_replacement` | success | `{"user_id": 2, "workout_item_id": 2, "reason": "Discomfort"}` |
| 3 | `mcp-agent` | `log_coaching_feedback` | success | `{"user_id": 2, "workout_item_id": 3, "rating": 8, "comment": "Good session"}` |
| 4 | `mcp-agent` | `register_injury_constraint` | success | `{"user_id": 2, "injury_name": "Knee (Колени)"}` |
| 5 | `mcp-agent` | `read_profile` | success | `{"user_id": 2}` |
| 6 | `mcp-agent` | `read_guidelines` | success | `{}` |
| 7 | `mcp-agent` | `read_history` | success | `{"user_id": 2}` |
| 8 | `mcp-agent` | `log_coaching_feedback` | error | `{"user_id": 2, "workout_item_id": 3, "rating": 11, ...}`; detail: «Оценка effort должна быть от 1 до 10 (или -1 для пропуска).» |

Эти же записи видны через админский API `GET /api/admin/audit-log` под администратором: [`evidence/admin_audit_api.json`](evidence/admin_audit_api.json), [`evidence/admin_audit_api_summary.txt`](evidence/admin_audit_api_summary.txt).

**Маскирование секретов.** MCP-инструменты не передают секретные поля в payload, поэтому общий хелпер аудита `app.services.audit.log_audit` дополнительно проверен на тестовом payload (значения — не реальные секреты) с той же БД:

```python
log_audit(s, actor="audit-masking-check", action="masking_probe",
          payload={"password": "probe-password",
                   "nested": {"api_key": "probe-key", "access_token": "probe-token", "safe": "visible"}})
```

Фактически сохранено в PostgreSQL:

```json
{"nested": {"safe": "visible", "api_key": "***", "access_token": "***"}, "password": "***"}
```

См. [`evidence/masking_probe.txt`](evidence/masking_probe.txt), [`evidence/masking_probe.py`](evidence/masking_probe.py), [`evidence/masking_row.txt`](evidence/masking_row.txt); строка также видна в `/api/admin/audit-log` (id 9).

---

## 7.1. Повторная проверка на стеке Docker Compose

После запуска Docker daemon стек `db + api + mcp` из `AI-Coach-backend/docker-compose.yml` был поднят и проверен (`docker compose up -d --build --wait`, все три контейнера `healthy`).

Поскольку на хосте порт 5432 был занят локальным PostgreSQL, а порт 8000 — локальным dev-сервером API, для запуска использована копия compose-файла с хостовыми портами `55434:5432` (db) и `18000:8000` (api); MCP опубликован на штатном порту `8001:8001`. Внутри контейнерной сети API работает на `api:8000`, MCP зависит от его healthcheck.

| Проверка | Команда / запрос | Результат | Доказательство |
| --- | --- | --- | --- |
| Контейнеры | `docker ps` | `ai-coach-db`, `ai-coach-backend`, `ai-coach-mcp` — `Up (healthy)` | [`docker/docker_ps.txt`](evidence/docker/docker_ps.txt) |
| REST API контейнера | `GET /health`, `/health/db`, `/api/exercises?skip=0&limit=1`, `/api/workouts/form-data` | `{"status":"ok","version":"1.0.0"}`; `{"status":"ok","database":"ok"}`; `200`, `Content-Range: exercises 0-0/2909`; `200` | SQL-проверка контейнера: `exercises=2909`, `users=2`; [`docker/docker_api_logs.txt`](evidence/docker/docker_api_logs.txt) |
| Примитивы MCP | MCP Inspector CLI 2.13.0 → `http://127.0.0.1:8001/mcp` | 4 tool, 3 resource (1 статический + 2 шаблона), 3 prompt | [`docker/docker_inspector_*.json`](evidence/docker/) |
| Вызовы 4 tools | `request_safe_workout_plan` (user 2, Quadriceps/Glutes, 45), `find_exercise_replacement` (item 2), `log_coaching_feedback` (item 3, rating 8), `register_injury_constraint` (Knee) | `workout_id=1`, `blocked_flags=["Spine_Load"]`; замена `Square Hop` → `Alternate Leg Diagonal Bound`; `rating=8`; `Knee_Load` добавлен | [`docker/docker_call_*.json`](evidence/docker/) |
| Чтение 3 resources и 3 prompts | `resources/read`, `prompts/get` | все 3 ресурса вернули данные из контейнерной БД, все 3 промпта отрендерены | [`docker/docker_res_*.json`](evidence/docker/), [`docker/docker_prompt_*.json`](evidence/docker/) |
| Аудит | SQL в контейнере `ai-coach-db` | 7 записей `mcp-agent` (все `success`) + запись `masking_probe` | [`docker/docker_audit_rows.txt`](evidence/docker/docker_audit_rows.txt) |
| Маскирование секретов | `log_audit` внутри контейнера `ai-coach-mcp` на тестовом payload | `password`, `api_key`, `access_token` → `***`, `safe` → `visible` | [`docker/docker_masking_probe.txt`](evidence/docker/docker_masking_probe.txt) |

---

## 8. Ограничения проверки

- **Docker-стек `db + api + mcp`** проверен дважды: первично — без Docker (локальный PostgreSQL 17 и Python-запуск `mcp_server.server`), затем — на поднятом стеке `docker compose` (раздел 7.1, все контейнеры `healthy`).
- **MCP Inspector использован в режиме CLI** (официальный пакет `@modelcontextprotocol/inspector@2.13.0`), без скриншотов веб-интерфейса Inspector.
- Не проверялось подключение к Claude Desktop / Cursor / иному LLM-клиенту (в окружении нет таких клиентов) и размещение MCP на облачном Render (`render.yaml` описывает только REST API).
- Официальный Python MCP-клиент по stdio наследует не все переменные окружения: при запуске ему нужно явно передать `DATABASE_URL` (см. `mcp_stdio_client.py`); без этого сервер использует значение из `.env`.
