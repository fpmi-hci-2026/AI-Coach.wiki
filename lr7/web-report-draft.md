# ЛР7 — вклад роли B (web и CI web), черновик

**Дата:** 2026-12-15, Спринт 0.
**Репозиторий:** `AI-Coach-web` (локально `master` после merge ветки `lr7/web-auth-catalog`).
**Автор коммитов:** `An3step <an3step@gmail.com>` (глобальная git-идентичность роли B).
**Важно:** push `AI-Coach-web` в `origin` не выполнен — GitHub отклонил доступ (`Permission to fpmi-hci-2026/AI-Coach-web.git denied to An3step`, HTTP 403). Коммиты готовы локально (`master` = `f8c2196...`), см. [`manifest.md`](manifest.md). Требуется push из аккаунта с доступом к организации. Wiki-материалы при этом запушены в `AI-Coach.wiki` (`origin/master`).
**Синхронизация с замороженным контрактом:** после обновления backend ролью A (`AI-Coach-backend` `master` `96215a7`, 31 путь / 44 операции; Спринт 1 A — `f1e48ed`) API-клиент web сверен и обновлён под замороженный контракт: `UserOut.equipment/injuries`, `PUT /api/users/me/profile`, `FormData.levels/types`, `workout_id`/`workout_item_id`/`xai`/`safety_verified`/`safety`, `POST /api/workouts/items/{id}/replace`, `comment` в feedback, история с `rating`, CRUD `/api/admin/equipment`, `/health`, `/health/db`. Тексты ошибок авторизации выровнены с `detail` backend (`81fd2bb`).

## Что сделано именно в ЛР7 (роль B)

| Требование методички | Что сделано | Путь/ссылка | Проверка/доказательство | Коммит/автор |
| --- | --- | --- | --- | --- |
| Настройка проекта web | Next.js 16 + React 19 + TypeScript strict, скрипты `typecheck`, `test`, `test:coverage`, `lint`, `build` | `AI-Coach-web/package.json`, `tsconfig.json`, `vitest.config.ts` | `npm run typecheck` — 0 ошибок; `npm run build` — успешно, 11 маршрутов | `cf0d7c3` (LR7 CI), `d7f194d`, `6932738` / An3step |
| Первая страница/экран и базовые экраны | Лендинг `/`, вход `/login`, регистрация `/register`, защищённые маршруты `/catalog`, `/generator`, `/history`, `/profile`, `/admin`; каркасы неготовых разделов честно помечены «раздел в разработке» | `AI-Coach-web/src/app/`, `src/components/` | `curl` к `next start`: `/`, `/login`, `/register`, `/catalog` → HTTP 200; `login`/`register` содержат `data-testid` | `6932738`, `1a71428` / An3step |
| Интеграция с API по замороженному контракту ЛР7 | Типизированный API-клиент: system (`health`, `healthDb`), auth (`register`, `login` form-urlencoded, `me`, `updateProfile`, password-reset), workouts (`form-data`, `generate`, `feedback`, `replaceWorkoutItem`, `history`, `stats`, `{id}`), exercises (поиск с фильтрами/пагинацией и `Content-Range`, карточка), admin CRUD (difficulty-words, injuries, equipment, settings, users, exercises, audit, stats) | `AI-Coach-web/src/lib/api/client.ts`, `types.ts` | 17 unit-тестов API-клиента (vitest) | `6932738`, `36119e5` / An3step |
| Аутентификация и защищённые маршруты | `AuthProvider` (JWT в localStorage, восстановление сессии через `/api/users/me`, выход), `ProtectedRoute` (редирект на `/login?next=…`), проверка роли `admin` | `src/components/AuthProvider.tsx`, `ProtectedRoute.tsx`, `ProtectedShell.tsx`, `src/app/login`, `register` | unit-тесты валидации/ошибок/хранилища; логика проверена typecheck/build | `6932738` / An3step |
| CI с проверкой качества и тестами до сборки | Триггер `master`/`main`/`develop`/`lab*`/`feature/**`; job `quality` (`typecheck`, `lint`, `test:coverage`, артефакт `coverage`), job `build` (`needs: quality`), job `sonar` (`needs: [quality, build]`, скачивает покрытие, при наличии секретов — `sonarqube-scan-action@v5` и `sonar.qualitygate.wait=true`, без секретов — явный warning и пропуск сканирования) | `.github/workflows/ci.yml`, `docs/infra.md` | Локально: `npm run typecheck`, `npm run lint` — 0 ошибок; `npm run test:coverage` — 35 тестов, 99,66 % строк; `npm run build` — успешно. Облачный прогон не подтверждён (нет секретов; коммиты до `f8c2196` в `origin/master`, новые `81fd2bb`/`b183bf7` ждут push) | `cf0d7c3`, `faff044`, `81fd2bb` / An3step |
| Отчёт и вклад | Этот документ и манифест | `lr7/web-report-draft.md`, `lr7/manifest.md` | Ревью | коммит wiki / An3step |

## Проверки (локально, 2026-12-15)

| Команда | Результат |
| ------- | --------- |
| `npm run typecheck` | exit 0, ошибок нет |
| `npm run lint` | exit 0, 0 errors / 0 warnings |
| `npm run test` | 4 файла, 35 тестов — все passed |
| `npm run test:coverage` | 35 тестов; statements 99,66 %, branches 98,79 %, functions 100 %, lines 99,66 % по `src/lib/**` (без `types.ts`) |
| `npm run build` | успешно; маршруты `/`, `/login`, `/register`, `/catalog`, `/generator`, `/history`, `/profile`, `/admin`, `/icon.svg`, `/_not-found` |
| `next start` + HTTP-проверка | `/`, `/login`, `/register`, `/catalog` — HTTP 200 |

## Что не сделано / границы

- **Не сделано (честно):** push в GitHub (403), облачный прогон CI и реальный Sonar quality gate (нужны push и секреты `SONAR_TOKEN`, `SONAR_HOST_URL`); backend-каркас и замороженный контракт уже есть у роли A (`96215a7`), но сквозной сценарий web «регистрация → вход → каталог → генерация» через реальный API ещё не проверялся — генерация как экран/web-интеграция запланирована на Спринт 1–2, мобильное приложение — зона A.
- **Не входит в роль B и не делалось:** backend (`AI-Coach-backend/**`), mobile (`AI-Coach-mobile/**`), контракт API, импорт датасета, MCP, Docker/облако backend.
- **Осталось на следующие ЛР/спринты:** полный функционал экранов (генератор, выполнение, история, профиль, админка, ИИ-помощник), интеграция с реальным API, Lighthouse/W3C, скриншоты, финальный отчёт ЛР7 (после разделов роли A).
