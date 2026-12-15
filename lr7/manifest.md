# Манифест ЛР7 (роль B)

**Дата:** 2026-12-15, Спринт 0
**Исполнитель:** роль B, git-идентичность `An3step <an3step@gmail.com>`

## Хеши репозиториев на входе

| Репозиторий | Ветка | Коммит на входе | Коммит после Спринта 0 | Кто менял |
| ----------- | ----- | --------------- | ---------------------- | --------- |
| `AI-Coach-web` | `master` | `e2f5bd33361c11156067228ffb453248654624c7` | `origin/master` = `f8c2196d6eb22f6c9ca8b522f6450a51e56907e1` (запушено из аккаунта с доступом); локальный `master` = `b183bf76eb7443391c44197f99d9f589d15ee0de` (новые `81fd2bb`, `b183bf7` ждут push) | роль B |
| `AI-Coach-backend` | `master` | `296d99a4fd2ec81e1283a867c2eb2c41420bcda5` | `f1e48ed48e8d1849fc457bcb3d724954065064b3` (Спринты 0–1) | роль A (B только читал контракт) |
| `AI-Coach-mobile` | `master` | `1cf780b199dbefcecd657895701eddb60f023abb` | `707099a753b1c9468418be6e8f29d70cfda7ca13` (Спринт 1) | роль A |
| `AI-Coach.wiki` | `master` | `03ea27a55d83de97a9a25de7baf6b90a2d000282` → pull `3f82171...` | коммиты роли B `1f08f25`, `8b94c7e`, `d1e07a4` (запушены); новые правки после handoff A — см. `git log` | роль A (`lr7/backend-prompt-journal.md`, `role-a-*.md`), роль B |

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
| `81fd2bb` | LR7 | align auth error messages with backend detail texts | An3step |
| `b183bf7` | LR7 | merge auth error alignment | An3step |

**Push:** коммиты по `f8c2196` уже находятся в `origin/master` (запушены из аккаунта с доступом). Новые коммиты `81fd2bb`, `b183bf7` пока только локально: `git push` для `An3step` по-прежнему возвращает HTTP 403; требуется push из аккаунта с доступом.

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

- `AI-Coach-web` (`origin/master`): `f8c2196d6eb22f6c9ca8b522f6450a51e56907e1`; локальный `master` = `b183bf76eb7443391c44197f99d9f589d15ee0de` (ожидает push).
- `AI-Coach-backend` (`origin/master`): `f1e48ed48e8d1849fc457bcb3d724954065064b3` (Спринт 1 A).
- `AI-Coach-mobile` (`origin/master`): `707099a753b1c9468418be6e8f29d70cfda7ca13` (Спринт 1 A).
- `AI-Coach.wiki`: коммиты B `1f08f25`, `8b94c7e`, `d1e07a4` и последующие правки после handoff A (см. `git log origin/master`).
