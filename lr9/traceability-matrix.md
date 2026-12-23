# Матрица трассируемости ЛР9

**Объект:** `AI-Coach-web` (Next.js) + `AI-Coach-backend` (FastAPI, контракт `openapi/openapi.yaml`, 31 путь / 44 операции).
**Источники требований:** [SRS](../Техническое%20задание%20%28SRS%29.md), [Пользовательские истории](../Пользовательские%20истории.md) (US-01…US-10), контракт OpenAPI, [test-ids](../../AI-Coach-web/docs/test-ids.md).
**Фактические автотесты:** `AI-Coach-web/e2e/tests/**`; статус «Пройден» подтверждён финальным зелёным прогоном CI (см. [`test-report.md`](test-report.md)).

## 1. User Story → тест-кейсы → фактические автотесты

| US | Требование (SRS / US) | Тест-кейсы | Фактические автотесты (UI / API / unit) | Статус |
| -- | --------------------- | ---------- | --------------------------------------- | ------ |
| **US-01** | Регистрация, вход, JWT, сессия, восстановление доступа (SRS 3.1) | TC-AUTH-01…09, TC-STATES-03 | UI `auth.spec.ts` (14 тестов: регистрация, вход, неверный пароль, неизвестный e-mail, дубликат, граница 7/8, валидация, выход, редиректы `?next=`, 429, forgot/reset); API `auth-catalog.spec.ts` API-02, API-03, API-04, API-05; unit `validation.test.ts`, `auth.test.ts`, `client.test.ts` | Пройден |
| **US-02** | Анкета и генерация плана (SRS 3.3) | TC-GEN-01, TC-GEN-02, TC-GEN-05…08, TC-STATES-04 | UI `generator.spec.ts` (валидация, custom-режимы, успешная генерация, Body Only, лимит 8 мышц, сброс), `states.spec.ts` (ошибка meta/500/422); API `workouts.spec.ts` API-09, API-10; unit `generator.test.ts` | Пройден |
| **US-03** | Безопасный план с медицинскими ограничениями (SRS 3.3, 6.4) | TC-GEN-03, TC-GEN-05, TC-GEN-07 | UI `generator.spec.ts` → «безопасность: ограничение Spine…» (сводка, флаги, исключено, проверка `Spine_Load=0` в API); API-11 (Spine, `injuries=[]`, профиль через `null`) | Пройден |
| **US-04** | Объяснение рекомендаций XAI (SRS 3.3) | TC-GEN-04, TC-CAT-02 | UI `generator.spec.ts` → «XAI-модалка…» (текст, фокус, Escape, возврат фокуса); API-09 (непустой `xai`), API-12 (`xai` в деталях) | Пройден |
| **US-05** | Каталог: поиск, фильтры, пагинация (SRS 3.6) | TC-CAT-01…06, TC-STATES-01, TC-STATES-02, TC-STATES-04 | UI `catalog.spec.ts` (8), `states.spec.ts` (ошибка справочников); API-07 (поиск/фильтры/пагинация/`Content-Range`), API-08 (границы/404/422); unit `client.test.ts` | Пройден |
| **US-06** | История тренировок и статистика (SRS 3.5, 4.3) | TC-HIST-01…04, TC-FB-02 | UI `history.spec.ts` (пусто, список/детали, статистика/период, пагинация, ошибки списка/статистики); `workout.spec.ts` (переход в историю); API-15 (`history`/`stats`); unit `history.test.ts` | Пройден |
| **US-07** | Офлайн-чтение плана (мобильное приложение) | — | Вне объёма web-автоматизации (покрыто тестами `AI-Coach-mobile`); ограничение зафиксировано в тест-плане | Вне объёма |
| **US-08** | Оценка 1–10, пропуск, замена упражнения (SRS 3.4) | TC-FB-01…05, TC-REG-01, TC-HIST-02 | UI `workout.spec.ts` (9: оценки/upsert, пропуск, замена, BUG-01, таймер, слоты, завершение, ошибки/403); API-12, API-13, API-14; unit `workouts.test.ts` | Пройден |
| **US-09** | Справочник ограничений, админ-доступ, RBAC (SRS 3.7, 6.3) | TC-ADM-01, TC-ADM-02, TC-ADM-05…08, TC-REG-03 | UI `admin.spec.ts` (11: вкладки, CRUD ограничений, валидация/409, RBAC 403, веса, слова, инвентарь, пользователи, упражнения, аудит); API-16…API-19, API-21, API-22; unit `admin.test.ts` | Пройден |
| **US-10** | Веса модели и активный профиль (SRS 3.7) | TC-ADM-03, TC-ADM-08, TC-REG-02 | UI `admin.spec.ts` (валидация весов, создание/удаление неактивного, 409 активного, инвариант); API-20; unit `admin.test.ts` | Пройден |
| **НФТ** | Доступность, адаптивность, производительность, визуальная стабильность (SRS 5.1, 6.2, 6.5) | TC-A11Y-01…05, TC-STATES-01…04 | UI `a11y.spec.ts` (7: axe на 9 экранах/вкладках, клавиатура, skip-link), `mobile.spec.ts` (5), `mobile-visual.spec.ts` (2), `visual.spec.ts` (4); k6 `k6/smoke.js`; unit-покрытие web 98,94 % строк, backend 97,24 % | Пройден |

## 2. Фактические API-тесты (23 теста, `e2e/tests/api`)

| ID | Метод и путь | Проверки | Коды |
| -- | ------------ | -------- | ---- |
| API-01 | `GET /health`, `GET /health/db` | JSON-схема `{status, version}`, `{status, database}` | 200 |
| API-02 | `POST /api/users/register` | `UserOut`, дубликат e-mail, невалидный e-mail, короткий пароль | 201, 400, 422 |
| API-03 | `POST /api/users/login` (form-urlencoded) | `Bearer` JWT (3 сегмента), неверный пароль, неизвестный e-mail, пустое тело | 200, 401, 422 |
| API-04 | `GET /api/users/me`, `PUT /api/users/me/profile` | Bearer/401/битый токен; частичное обновление, `[]` очищает, невалидный уровень/инвентарь, 401 | 200, 400, 401, 422 |
| API-05 | `POST /api/users/password-reset`, `/confirm` | 202 для существующего и неизвестного (одинаковый ответ), 422; невалидный токен 400, короткий токен/пароль 422 | 202, 400, 422 |
| API-06 | `GET /api/workouts/form-data` | Ключи и содержимое `FormData`: muscles, equipment, injuries, levels, types | 200 |
| API-07 | `GET /api/exercises` | `Content-Range`, пагинация без пересечений, поиск без учёта регистра, комбинированные фильтры, пустой результат | 200 |
| API-08 | `GET /api/exercises`, `/api/exercises/{id}` | `limit=0/101`, `skip=-1`, `q>100` → 422; карточка 200 с `features`, 404, `id=0` → 422 | 200, 404, 422 |
| API-09 | `POST /api/workouts/generate` | 401 без токена; 200 `WorkoutResponse`, схема элементов, `safety`, `equipment=[]` → только Body Only | 200, 401 |
| API-10 | `POST /api/workouts/generate` | `duration` 29/121, пустые/9 мышц, неверный уровень → 422; границы 30/120 → 200 | 200, 422 |
| API-11 | `POST /api/workouts/generate`, `GET /api/workouts/{id}` | Spine: `blocked_flags`, `excluded_count`, `Spine_Load=0` у всех элементов; `injuries=[]` отключает; `null` берёт профиль | 200 |
| API-12 | `GET /api/workouts/{id}` | Владелец 200 (схема, порядок, `features`), чужой 403, несуществующий 404, без токена 401 | 200, 401, 403, 404 |
| API-13 | `POST /api/workouts/feedback` | `rating` 0/11/100/−2 → 422; −1 → пропуск; 1/10/8/6 upsert; чужой 403; несуществующий 404; без токена 401 | 200, 401, 403, 404, 422 |
| API-14 | `POST /api/workouts/items/{id}/replace` | 200 схема `ReplacementResponse` или 409 `detail`; сброс `rating=-1, is_skipped=false`; чужой 403, 404, 401 | 200, 401, 403, 404, 409 |
| API-15 | `GET /api/workouts/history`, `/stats` | `Content-Range`, порядок новые → старые, `duration/muscles`, rating/skipped, пагинация; `stats` агрегаты, `period_days` 0/366/−5 → 422 | 200, 422 |
| API-16 | `GET /api/admin/*` (8 маршрутов), `POST /api/admin/injuries` | 401 без токена и 403 для роли `user` на всех admin-маршрутах; admin получает 200 | 200, 401, 403 |
| API-17 | `/api/admin/injuries` CRUD | 201, список + `Content-Range`, 200 карточка/обновление, дубликат 409, пустые поля 422, DELETE 200, повторный DELETE 404 | 200, 201, 404, 409, 422 |
| API-18 | `/api/admin/difficulty-words` CRUD | 201, дубликат 409, отрицательный модификатор/пустое слово 422, 200 обновление, DELETE 200, повторный 404 | 200, 201, 404, 409, 422 |
| API-19 | `/api/admin/equipment` CRUD | 201, дубликат 409, список, DELETE 200, повторный 404; удаление Body Only → 409 | 200, 201, 404, 409 |
| API-20 | `/api/admin/settings` CRUD | Ровно один активный профиль; деактивация/удаление активного → 409; веса −0.1/1.1 и пустое имя → 422; создание, активация (остальные деактивируются), восстановление, DELETE 200/404 | 200, 201, 404, 409, 422 |
| API-21 | `/api/admin/users` | Список и `Content-Range`; карточка; роль user → admin (подтверждается `/me`) → user; невалидная роль 422, 404, 403; `skip=-1` → 422 | 200, 403, 404, 422 |
| API-22 | `/api/admin/exercises`, `/audit-log`, `/stats` | Каталог 10 из 2909, карточка с `features`, 404/422; аудит: схема, фильтры `status`/`action`, пагинация, 422; статистика: ключи и `active_settings=1` | 200, 404, 422 |
| API-23 | Гибридная подготовка | Пользователь и профиль, созданные через API, согласованы в `/me` и `/api/admin/users/{id}` | 200, 201 |

## 3. Фактические UI-тесты (83 логических теста; Chromium + Firefox)

| Файл | Кол-во | Проекты / viewport | Покрытие |
| ---- | ------ | ------------------ | -------- |
| `ui/auth.spec.ts` | 14 | desktop 1440×900 | регистрация, вход, ошибки, границы, выход, редиректы, `?next=`, 429, forgot/reset |
| `ui/catalog.spec.ts` | 8 | desktop | загрузка, поиск, фильтры, сброс, пагинация, пусто, loading, 500/retry |
| `ui/generator.spec.ts` | 8 | desktop | валидация, custom-режимы, генерация, XAI (BUG-04), safety, Body Only, лимит, сброс |
| `ui/workout.spec.ts` | 9 | desktop | оценки/upsert, пропуск, замена, BUG-01, таймер, слоты, завершение, invalid/404, 403 |
| `ui/history.spec.ts` | 6 | desktop | пусто, список/детали, статистика/период, пагинация, ошибки списка/статистики |
| `ui/profile.spec.ts` | 5 | desktop | просмотр, частичное обновление, очистка, добавление, ошибка сохранения |
| `ui/admin.spec.ts` | 11 | desktop | вкладки, CRUD ограничений/слов/инвентаря, 409, RBAC, веса/инвариант, пользователи, упражнения, аудит |
| `ui/states.spec.ts` | 4 | desktop | ошибки meta/500/422 генератора, предупреждение справочников каталога |
| `ui/a11y.spec.ts` | 7 | desktop | axe (5), клавиатурный вход, skip-link |
| `ui/visual.spec.ts` | 4 | desktop | эталонные скриншоты `/login`, `/catalog`, `/generator`, `/history` |
| `ui/mobile.spec.ts` | 5 | mobile 375×812 | нижняя навигация, админ-ссылка, overflow, тач-цели, форма входа |
| `ui/mobile-visual.spec.ts` | 2 | mobile 375×812 | эталонные скриншоты `/login`, `/catalog` |
| **Итого UI** | **83** | 76 desktop × 2 браузера + 7 mobile × 2 браузера = 166 UI-исполнений; +23 API +1 setup = **190 исполнений** | |
| `setup/auth.setup.ts` | 1 | без браузера | генерация `.auth/admin.json`, `.auth/user.json` (storageState) |

## 4. Уровни пирамиды и фактические метрики

| Уровень | Инструмент | Факт | Покрытие / порог |
| ------- | ---------- | ---- | ---------------- |
| Модульные web | Vitest 3.2 + v8 | 86 тестов (11 файлов), 100 % pass | 98,94 % строк / 97,90 % ветвей (порог 60 %) |
| Модульные backend | pytest | 169 тестов (по отчёту backend CI, backend не изменялся) | 97,24 % (порог 60 %) |
| Интеграционные API | Playwright `request` | 23 теста | контракт OpenAPI, коды 200/201/400/401/403/404/409/422 |
| UI E2E | Playwright 1.66 + POM | 83 логических теста (166 исполнений) | 1440×900 и 375×812, Chromium + Firefox |
| Визуальная регрессия | `toHaveScreenshot` | 6 тестов (12 сравнений) | 4 desktop + 2 mobile, `maxDiffPixelRatio=0.02` |
| Доступность | `@axe-core/playwright` | 5 axe-тестов (9 экранов/вкладок) + 2 клавиатурных | 0 critical/serious после исправления BUG-02/BUG-03 |
| Нагрузочный smoke | k6 | 10 VU × 30 c, 7446 запросов | p95 12,46 мс < 500 мс; ошибок 0 % < 1 %; checks 100 % > 99 % |
| Ручные чек-листы | чек-листы ЛР6 | выборочно (эстетика, тексты) | вне автоматизации |

## 5. Связь с ЛР6 и ограничения

- Чек-листы ЛР6 (`lr6/data/real_checklists.csv`) остаются актуальными для ручной экспертной проверки
  (визуальная эстетика, тональность текстов, экспертная корректность описаний упражнений); их
  автоматизируемая часть перекрыта UI-тестами и axe. Результаты ручной проверки в ЛР9 отдельно
  не проводились (фокус ЛР9 — автоматизация).
- US-07 (офлайн-режим) относится к мобильному приложению и вне объёма web-тестов.
- Валидное подтверждение сброса пароля через UI не автоматизировано: токен доступен только в
  dev-логе backend (валидный сценарий покрыт pytest backend).
- Дефекты и цикл red → green: [`defects/`](defects/) (BUG-01…BUG-04), сводка — в [`test-report.md`](test-report.md).
