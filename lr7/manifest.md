# Манифест ЛР7 (роль B)

**Дата:** 2026-12-15, Спринт 0
**Исполнитель:** роль B, git-идентичность `An3step <an3step@gmail.com>`

## Хеши репозиториев на входе

| Репозиторий | Ветка | Коммит на входе | Коммит после Спринта 0 | Кто менял |
| ----------- | ----- | --------------- | ---------------------- | --------- |
| `AI-Coach-web` | `master` | `e2f5bd33361c11156067228ffb453248654624c7` | `f8c2196d6eb22f6c9ca8b522f6450a51e56907e1` (локально, не запушено — 403) | роль B |
| `AI-Coach-backend` | `master` | `296d99a4fd2ec81e1283a867c2eb2c41420bcda5` | `96215a7e1bc5b428bca0d377e3b65aa6551e226c` | роль A (B только читал контракт) |
| `AI-Coach-mobile` | `master` | `1cf780b199dbefcecd657895701eddb60f023abb` | `7762543` (по журналу A) | роль A |
| `AI-Coach.wiki` | `master` | `03ea27a55d83de97a9a25de7baf6b90a2d000282` → pull `c4209215017ea3c1726aa4f8df0b33621d7321fb` | коммит роли B `1f08f25a61b44f021138a8541ee8d79b2fadd48d` (запушен; финальный HEAD с манифестами `8b94c7e...`) | роль A (`lr7/backend-prompt-journal.md`), роль B |

## Ветки и коммиты роли B в `AI-Coach-web`

Ветки (все смержены в локальный `master` через `--no-ff`):

- `lr7/web-auth-catalog` (`67a6602a4d8e7d3966d6863adeefa0026012fa6c`)
- `lr7/web-contract-sync` (`36119e5...`)
- `lr7/web-ci-sonar-guard` (`faff044...`)

| Коммит | Тип | Сообщение | Автор |
| ------ | --- | --------- | ----- |
| `cf0d7c3` | LR7 | fix web CI pipeline on master | An3step |
| `d7f194d` | LR8 | add design tokens and base styles | An3step |
| `6932738` | LR7 | add API client and auth pages | An3step |
| `1a71428` | LR8 | add catalog screen with filters and pagination | An3step |
| `67a6602` | LR7 | update web README for sprint 0 | An3step |
| `f1b9b32` | LR7 | merge web sprint 0 (auth, catalog, CI, design tokens) | An3step |
| `36119e5` | LR7 | sync web API client with frozen contract | An3step |
| `65b61d5` | LR7 | merge frozen contract sync into web | An3step |
| `faff044` | LR7 | skip Sonar scan without secrets with explicit warning | An3step |
| `f8c2196` | LR7 | merge Sonar guard into web CI | An3step |

**Push:** `git push origin master lr7/web-auth-catalog` → `remote: Permission to fpmi-hci-2026/AI-Coach-web.git denied to An3step`, HTTP 403. Коммиты локальные; требуется push из аккаунта с доступом.

## Коммиты роли B в `AI-Coach.wiki`

- `1f08f25a61b44f021138a8541ee8d79b2fadd48d` — `LR7/LR8/LR9: add wiki skeleton, web reports, manifest and questions` (файлы `Home.md`, `Лабораторная-7..9.md`, `lr7/README.md`, `lr7/web-report-draft.md`, `lr7/questions.md`, `lr7/prompts.md`, `lr7/manifest.md` и аналогичные `lr8/`, `lr9/`).
- Файл роли A `lr7/backend-prompt-journal.md` не редактировался.

## Вклад и проверки роли B

| Требование | Артефакт | Проверка |
| ---------- | -------- | -------- |
| Web: настройка проекта, первые экраны | `AI-Coach-web/src/app/`, `src/components/` | `npm run typecheck` — 0 ошибок; `npm run build` — успешно |
| API-клиент по замороженному контракту | `src/lib/api/client.ts`, `types.ts` | 17 unit-тестов API-клиента |
| Модульные тесты web | `src/lib/**/*.test.ts` | 35 passed; покрытие `src/lib/**`: statements 100 %, branches 99,37 %, functions 100 %, lines 100 % |
| CI web | `.github/workflows/ci.yml`, `docs/infra.md` | Локально все шаги выполнены; облачный прогон/Sonar не подтверждены (403, нет секретов) |
| Отчёт и вклад | `lr7/web-report-draft.md`, этот манифест | Ручная сверка фактов |

## Выходной хеш

- `AI-Coach-web` (`master`, локально): `f8c2196d6eb22f6c9ca8b522f6450a51e56907e1`.
- `AI-Coach.wiki` (поверх `c420921`, запушен в `origin/master`): `1f08f25a61b44f021138a8541ee8d79b2fadd48d`; финальный HEAD с коммитом манифестов — `8b94c7e...` (см. `git log origin/master`).
