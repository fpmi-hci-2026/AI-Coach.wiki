# Отчёт по тестированию ЛР9

**Проект:** AI-фитнес-ассистент (AI Coach).
**Объект:** `AI-Coach-web` (Next.js 16) + REST API `AI-Coach-backend` (FastAPI + PostgreSQL 16, контракт `openapi/openapi.yaml`: 31 путь / 44 операции).
**Дата:** 23.12.2026. **Статус:** тестирование завершено; финальный CI зелёный.
**Связанные материалы:** [`test-plan.md`](test-plan.md), [`test-cases.md`](test-cases.md), [`traceability-matrix.md`](traceability-matrix.md), [`defects/`](defects/), [`report-lr9.pdf`](report-lr9.pdf), [`AI-Coach-web/e2e/README.md`](../../AI-Coach-web/e2e/README.md).

## 1. Краткий итог

| Показатель | Значение |
| ---------- | -------- |
| UI E2E (логических / исполнений) | **83 / 166** (76 desktop 1440×900 + 7 mobile 375×812; Chromium + Firefox) |
| API-тесты (Playwright `request`) | **23** (API-01…API-23) |
| Setup (storageState) | 1 |
| Всего исполнений в полном прогоне | **190** (23 API + 166 UI + 1 setup) |
| Unit web (Vitest) | **86 тестов**, 100 % pass, **98,94 % строк**, 97,90 % ветвей, 100 % функций (порог 60 %) |
| Unit backend (pytest) | **169 тестов**, **97,24 %** покрытия (по отчёту backend CI; backend не изменялся) |
| Визуальная регрессия | 6 тестов → **12 сравнений** (desktop + mobile, Chromium + Firefox), win32- и linux-эталоны |
| Доступность | 5 axe-тестов (9 экранов/вкладок) + 2 клавиатурных теста; **0 critical/serious** после исправлений |
| Нагрузочный smoke k6 | 10 VU × 30 с; **7446 запросов**, 0 % ошибок, **p95 12,46 мс**, checks 100 % (пороги пройдены) |
| Найдено и закрыто дефектов | **4** (BUG-01…BUG-04), цикл red → green для каждого |
| Flaky (локальный финальный прогон, retries=0) | **0** |
| SonarQube | не настраивался; quality gate **не подтверждён** |

## 2. Что реализовано

- **Playwright-проект** `AI-Coach-web/e2e` (TypeScript, `@playwright/test` 1.66.1, `@axe-core/playwright` 4.10): POM `pages/` (10 файлов, без assertions), `tests/` (15 spec-файлов), `fixtures/test.ts` (`api`, `user`, `adminToken`, `loginAs`), `utils/` (`env.ts`, `data.ts`, `api-client.ts`), `setup/auth.setup.ts` (storageState `.auth/admin.json`, `.auth/user.json`).
- **Проекты Playwright:** `setup`, `api`, `desktop-chromium`, `desktop-firefox` (1440×900), `mobile-chromium`, `mobile-firefox` (375×812). Локально `retries=0`, в CI `retries=1` и `workers=2`; `forbidOnly` в CI.
- **Тесты по группам:** AUTH 14, CAT 8, GEN 8, WORKOUT 9, HIST 6, PROFILE 5, ADMIN 11, STATES 4, A11Y 7, VISUAL 4 (desktop) + MOBILE 5 + MOBILE-VISUAL 2; API: auth-catalog 8, workouts 7, admin 8.
- **Docker-стенд** `e2e/docker-compose.e2e.yml`: PostgreSQL 16 + backend (миграции, seed, импорт 2909 упражнений) + web (standalone, `HOSTNAME=0.0.0.0`), healthcheck и `--wait`. В E2E-стенде лимитер `/api/users/*` включён с порогом 10000/мин (иначе параллельные тесты упираются в 429); сам 429 проверяется UI-тестом через `page.route`.
- **k6 smoke** `e2e/k6/smoke.js` с порогами `http_req_failed < 1 %`, `p95 < 500 мс`, `checks > 99 %`; результаты — `e2e/k6/results/smoke-summary.json`, `smoke-run.txt`.
- **E2E CI** `.github/workflows/e2e.yml`: checkout web + backend, установка браузеров с зависимостями, Docker-стек, k6, Playwright, публикация `playwright-report`, `test-results/junit.xml|results.json`, артефактов падений (screenshot/trace/video, docker-логи), k6; остановка стека `down -v` в `always()`. При первом push с visual-тестами workflow сгенерировал и закоммитил Linux-эталоны (коммит `3e5b323`, `[skip ci]`). Существующий `ci.yml` не изменён.
- **Дефекты:** 4 карточки в `docs/defects/` (web) и `lr9/defects/` (wiki); регрессионные тесты в наборе.
- **Документация:** `e2e/README.md`, обновлённые `README.md` (бейдж E2E, команды, метрики), `test-plan.md`, `test-cases.md` (57 записей), `traceability-matrix.md`, `Лабораторная-9.md`, PDF-отчёт `report-lr9.pdf` (HTML-исходник `report-lr9.html`, рендер `e2e/scripts/render-report.mjs`).

## 3. Метрики прогонов

### 3.1. Локальные прогоны (Windows 11, Node 24, Docker Desktop, Playwright 1.66.1, `retries=0`)

| Набор | Команда | Passed | Failed | Skipped | Flaky | Длительность |
| ----- | ------- | ------ | ------ | ------- | ----- | ------------ |
| Unit web | `npm run test:coverage` | 86 | 0 | 0 | 0 | 1,5 с |
| API | `npx playwright test --project=api` | 23 | 0 | 0 | 0 | 13,0 с |
| Полный E2E (все проекты) | `npx playwright test --workers=4` | **190** | 0 | 0 | 0 | см. итог финального прогона ниже |
| Визуальная регрессия | `npx playwright test --grep "@visual"` | 12 сравнений (+ setup) | 0 | 0 | 0 | 20,0 с |
| Root-проверки web | `typecheck`, `lint`, `test:coverage`, `build` | успешно | — | — | — | — |

**Финальный локальный E2E-прогон после стабилизации:** 190 passed, 0 failed, 0 skipped, 0 flaky, 2,5 мин (workers=4).

**Стабилизация под параллельным запуском (retries=0):**
1. `history.spec.ts` → «ошибка загрузки истории…» (Firefox): после `page.unroute` + «Повторить загрузку» карточка иногда не появлялась за 15 с; 12 изолированных повторов проходили. Route-перехват переведён на счётчик в обработчике: первый запрос — `fulfill 500`, последующие — `route.continue()` (аналогично для каталога, статистики истории и справочников генератора).
2. `api/admin.spec.ts` → API-22: проверка пагинации журнала аудита сравнивала `id` записей между двумя запросами (`skip=0` и `skip=1`), а параллельные тесты дописывают записи в общий журнал и сдвигают offset. Проверка стала структурной (размер страницы и `Content-Range: audit-log 0-0/N`, `1-1/N`), для фильтра `action=create_injury` тест сам создаёт и удаляет уникальную запись; добавлена межпроцессная файловая блокировка `utils/lock.ts` для тестов, меняющих активный профиль весов (API-20 и UI-тест 409).
3. `ui/admin.spec.ts` → «пользователи: смена роли…»: жёсткий лимит 60 страниц не находил пользователя на локальной базе, где накопилось 735 аккаунтов (сортировка по id, новые в конце). Число страниц вычисляется из общего количества пользователей (API) с запасом; тест проверен на базе 735 пользователей (9,6 с) и на свежем стенде.
4. После изменений — полный локальный прогон 190/190 на свежем Docker-стенде (`docker compose down -v` → `up -d --wait`).

### 3.2. k6 smoke (локально, 10 VU × 30 с)

| Метрика | Значение | Порог | Итог |
| ------- | -------- | ----- | ---- |
| `http_reqs` | 7446 (247,29 req/s), 2482 итерации (82,43 iter/s) | — | — |
| `http_req_duration` | avg 6,59 мс, med 6,65 мс, p(90) 10,0 мс, **p(95) 12,46 мс**, max 66,12 мс | p95 < 500 мс | PASS |
| `http_req_failed` | **0,00 %** (0 из 7446) | < 1 % | PASS |
| `checks` | **100 %** (17374 из 17374) | > 99 % | PASS |

Проверяемые конечные точки: `GET /health` (200, `status=ok`), `GET /api/exercises?skip=0&limit=12` (200, 12 элементов, `Content-Range: exercises 0-11/2909`), `GET /api/workouts/form-data` (200, непустой `muscles`).

### 3.3. Покрытие кода

| Модуль | Инструмент | Тестов | Statements / Lines | Branches | Functions | Порог |
| ------ | ---------- | ------ | ------------------ | -------- | --------- | ----- |
| `src/lib/**` (web) | Vitest 3.2 + v8 | 86 | **98,94 %** | 97,90 % | 100 % | 60 % |
| `app/**` (backend) | pytest-cov | 169 | **97,24 %** | — | — | 60 % |

Новый код исправления BUG-01 (`isItemRated`, `workoutItemStatusLabel`) покрыт unit-тестами на 100 %; `src/lib/workouts.ts` — 100 % строк и ветвей.

## 4. CI: красный и зелёные прогоны

| Прогон | Коммит | Что проверялось | Итог |
| ------ | ------ | --------------- | ---- |
| [E2E run 51410206771](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51410206771) (18:44–18:51 UTC) | `3283ba8` | Фреймворк, 23 API + 83 UI-теста, k6, CI | **failure** на шаге «Run Playwright tests»: падали регрессионные тесты BUG-01…BUG-04 (в Chromium и Firefox); k6 и сборка стека — success; артефакты `playwright-report`, `playwright-artifacts`, `test-results`, `k6-smoke` опубликованы |
| [CI run 51410206619](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51410206619) | `3283ba8` | `quality` + `build` (существующий `ci.yml`) | success |
| [E2E run 51412215504](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51412215504) (18:54–19:01 UTC) | `6f29911` | После исправлений BUG-01…BUG-04 (без visual-тестов) | **success**: 178 исполнений (23 API + 1 setup + 154 desktop/mobile без visual) + k6 |
| [CI run 51412215677](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51412215677) | `6f29911` | `quality` + `build` | success |
| [E2E run 51413682271](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51413682271) (19:01–19:07 UTC) | `cd054d6` (+ `3e5b323`) | Visual-тесты + автогенерация Linux-эталонов + полный набор 190 исполнений + k6 | **success** |
| [CI run 51413682207](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51413682207) | `cd054d6` | `quality` + `build` | success |
| [E2E run 51418425865](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51418425865) (19:25–19:30 UTC, 5m15s) | `0c44dba` | **Финальный прогон** после стабилизации: Docker-стек, k6, все проекты (190 исполнений, включая visual и Linux-эталоны), отчёты и артефакты (`k6-smoke`, `playwright-report` 386 КБ, `test-results`) | **success** |
| [CI run 51418426011](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51418426011) (2m55s) | `0c44dba` | `quality` (typecheck, lint, 86 unit-тестов с покрытием) + `build`; Sonar-скан пропущен (quality gate не подтверждён) | success |

**Финальный web-коммит:** `0c44dba` (`LR9: stabilize parallel tests, fix audit pagination check, add defect reports and E2E docs`); wiki-коммит с отчётом — `0b7b7de`.

Коммит `3e5b323` (`LR9: add linux visual baselines [skip ci]`) создан шагом workflow и содержит 12 Linux-эталонов (`*-linux.png`); Windows-эталоны (`*-win32.png`) закоммичены в `cd054d6`.

## 5. Трассируемость и тест-дизайн

- 53 функциональных/нефункциональных тест-кейса + 4 регрессионных (57 записей) в [`test-cases.md`](test-cases.md); покрыты все US, кроме US-07 (мобильный офлайн, вне объёма web).
- Матрица «US / требование → тест-кейс → конкретный автотест» — [`traceability-matrix.md`](traceability-matrix.md): 23 API-теста (API-01…API-23) и 83 UI-теста по файлам, с фактическими статусами.
- Техники: классы эквивалентности, граничные значения (пароль 7/8; длительность 29/30/120/121; 8/9 мышц; оценка 0/1/10/−1/11; веса −0,1/1,1; `limit` 0/1/100/101), таблицы состояний (loading/empty/error/retry, роли, таймер), попарное тестирование фильтров каталога.
- Ручная часть: чек-листы ЛР6 (эстетика, тональность, экспертная корректность) актуальны без изменений для ручной экспертной проверки; автоматизируемая часть перекрыта UI- и axe-тестами. Исходные данные чек-листов — [`lr6/data/real_checklists.csv`](../lr6/data/real_checklists.csv); отдельный ручной прогон в рамках ЛР9 не проводился.

## 6. Дефекты (red → green)

| ID | Дефект | Severity / Priority | Red | Fix | Green |
| -- | ------ | ------------------- | --- | --- | ----- |
| [BUG-01](defects/BUG-01.md) | После замены упражнения статус «Оценка -1 / 10» вместо «Не оценено» | Medium / High | run 51410206771 | `75776d5` | run 51412215504 |
| [BUG-02](defects/BUG-02.md) | Контраст `.choice__hint` на `/generator` 4,44:1 (WCAG 1.4.3, axe serious) | Medium / Medium | run 51410206771 | `0bc4f67` | run 51412215504 |
| [BUG-03](defects/BUG-03.md) | `aria-label` кнопок не содержит видимый текст (`/admin`, `/assistant`, axe serious) | Medium / Medium | run 51410206771 | `1797460` | run 51412215504 |
| [BUG-04](defects/BUG-04.md) | Escape в XAI-модалке не возвращает фокус на кнопку-источник | Low–Medium / Medium | run 51410206771 | `6f29911` | run 51412215504 |

Все исправления — в `AI-Coach-web/src/**`; backend и mobile не изменялись. Для каждого дефекта оформлены карточки с окружением, шагами, ожидаемым/фактическим результатом, причиной, исправлением и ссылками на CI/коммиты.

## 7. Flaky-анализ и стабилизация

1. **Гонки чтения состояния** (оценка, вкладки админки, ошибки полей валидации): заменены немедленные `expect(await method())` на авто-ожидающие `expect(locator)` и `expect.poll`; для вкладок — ожидание `selectedTabTestId`.
2. **Ошибки тестов, не связанные с приложением:** отсутствие навигации на `/admin` перед действиями во вкладках; `addInitScript` из `loginAs` восстанавливал токен после выхода (тест выхода переведён на реальный вход через форму); `npx playwright` из корня web подхватывал Vitest-файлы (запуск только из `e2e/`).
3. **Flaky под параллельной нагрузкой (retries=0):** (а) `history.spec.ts` в Firefox — после `page.unroute` повторный запрос иногда не получал ответа; перехват переведён на счётчик «первый запрос — 500, последующие — `route.continue()`»; (б) API-22 — сравнение `id` между страницами общего журнала аудита при параллельных записях; проверка пагинации стала структурной (`Content-Range`), тест сам создаёт запись для фильтра `action=create_injury`; для активного профиля весов добавлена межпроцессная блокировка `utils/lock.ts` (API-20 и UI-тест 409); (в) UI-тест смены роли пользователя — лимит страниц вычисляется из общего числа пользователей API (на локальной базе 735 аккаунтов). После фиксов — полный локальный прогон 190/190 на свежем стенде (retries=0), в CI — зелёные прогоны.
4. **Окружение:** лимитер 20/мин → 10000/мин в E2E-стенде; `HOSTNAME=0.0.0.0` для healthcheck web; отдельные visual-эталоны по платформам; фиксированные данные на скриншотах; ожидание `document.fonts.ready`.
5. **Политика CI:** `retries=1` только в CI; тест, прошедший со второй попытки, отражается как flaky в `results.json`/HTML. Локально `retries=0`, поэтому регрессии нестабильности видны сразу. В зелёных CI-прогонах job success; при необходимости анализа flaky используется артефакт `test-results/results.json`.

## 8. Готовность к релизу

| Критерий | Статус |
| -------- | ------ |
| Критические сценарии (вход, генерация, выполнение, оценка/пропуск/замена, история, профиль, админка) проходят | Выполнено |
| Контракт API подтверждён (23 теста, коды 200/201/400/401/403/404/409/422, `Content-Range`, роли) | Выполнено |
| Chromium + Firefox, 1440×900 и 375×812 | Выполнено |
| Доступность: 0 critical/serious (axe), клавиатура, skip-link | Выполнено (после BUG-02/BUG-03) |
| Визуальная регрессия desktop + mobile с эталонами Windows/Linux | Выполнено |
| Покрытие ≥ 60 %: web 98,94 %, backend 97,24 % | Выполнено |
| Нагрузочный smoke с порогами | Выполнено (p95 12,46 мс, 0 % ошибок) |
| E2E CI, Docker, отчёты и артефакты, бейдж | Выполнено |
| ≥ 3 дефекта red → green | 4 дефекта |
| SonarQube quality gate | **Не подтверждён** (не настраивался) |

**Вывод:** по критериям ЛР9 приложение готово к защите и демонстрации. Ограничения: валидное подтверждение сброса пароля через UI не автоматизировано (нет доставки писем, токен только в dev-логе backend; валидный сценарий — в pytest backend); rate limit 429 проверяется через `page.route`; Safari/WebKit, нативное приложение и MCP — вне объёма; ручная экспертная оценка контента — по чек-листам ЛР6; SonarQube quality gate не подтверждён.

## 9. Передача для финального отчёта и презентации

- Метрики для слайдов: 190 исполнений E2E (83 UI + 23 API + 1 setup), 86 unit web / 98,94 % строк, 169 backend / 97,24 %, 4 дефекта red → green, k6 p95 12,46 мс, 0 serious/critical axe, 12 визуальных сравнений.
- Ссылки: red CI `51410206771`, green CI `51412215504` и `51413682271`; коммиты `3283ba8` → `cd054d6` (+ `3e5b323`), фиксы `75776d5`, `0bc4f67`, `1797460`, `6f29911`.
- Артефакты: `AI-Coach-web/e2e/` (README, tests, k6, скрипт рендера отчёта), `AI-Coach-web/docs/defects/`, `AI-Coach.wiki/lr9/` (test-plan, test-cases, traceability-matrix, test-report, defects, report-lr9.pdf, report-lr9.html).
- Достоверность: все цифры получены реальными прогонами; SonarQube не подтверждён; служебные материалы и секреты в публичные репозитории не добавлялись.
