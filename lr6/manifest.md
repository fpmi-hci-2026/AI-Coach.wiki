# Манифест ЛР6 (роль B, Спринт 0)

**Дата:** 2026-12-15
**Исполнитель:** роль B, git-идентичность `An3step <an3step@gmail.com>`

## Хеши репозиториев на входе (до изменений роли B)

| Репозиторий | Ветка | Коммит | Примечание |
| ----------- | ----- | ------ | ---------- |
| `AI-Coach-backend` | `master` | `296d99a4fd2ec81e1283a867c2eb2c41420bcda5` | датасет добавлен ролью A; B не изменял |
| `AI-Coach-web` | `master` | `e2f5bd33361c11156067228ffb453248654624c7` | заглушка Next.js |
| `AI-Coach-mobile` | `master` | `1cf780b199dbefcecd657895701eddb60f023abb` | B не изменял |
| `AI-Coach.wiki` | `master` | `03ea27a55d83de97a9a25de7baf6b90a2d000282` | после `git pull` роль A добавила `lr7/backend-prompt-journal.md` (`c4209215017ea3c1726aa4f8df0b33621d7321fb`) |
| `AI-Coach` | `main` | `fad266d4101470c386981217766c782abcb9feca` | README роли A не изменялся |

## Коммиты роли B в `AI-Coach.wiki`

- `1f08f25a61b44f021138a8541ee8d79b2fadd48d` — `LR6: add wiki skeleton for LR6-LR9 with role B sprint 0 materials` (запушен в `origin/master`; финальный HEAD вместе с коммитом манифестов — `8b94c7e8e700bc84271d410e3556435b17e5ed0e`).
- Изменённые/добавленные файлы: `Home.md`, `Лабораторная-6.md`, `lr6/**`.

## Изменения других репозиториев ролью B

- `AI-Coach-web`: см. [`../lr7/manifest.md`](../lr7/manifest.md) (коммиты `cf0d7c3`, `d7f194d`, `6932738`, `1a71428`, `67a6602`, `36119e5`, `faff044`, merge `f1b9b32`, `65b61d5`, `f8c2196`).
- `AI-Coach-backend`, `AI-Coach-mobile`: **не изменялись**.

## Вклад и проверки

| Артефакт | Автор | Проверка |
| -------- | ----- | -------- |
| План тестирования, 7 заданий, выборка, критерии | роль B (ИИ-агент + ручная сверка) | Сверка с методичкой ЛР6 |
| Протоколы usability/SUS/card-sort/TreeJack/expectations | роль B | Ручная проверка |
| Чек-листы web/mobile (50+50) | роль B | Подсчёт пунктов, критические помечены |
| 12 моделей GOMS, 4 модели TLM | роль B | `python lr6/scripts/goms_tlm.py` — exit 0 |
| Шаблоны CSV, синтетические CSV (НЕ РЕАЛЬНЫЙ ОПРОС), скрипт `recalc.py` | роль B | `python lr6/scripts/recalc.py --data-dir lr6/data --out lr6/data/calculated_summary.md` — exit 0 |
| Отчёт-черновик, журнал промптов, вопросы | роль B | Ручная проверка; пометка о предварительных данных |

## Выходной хеш

- `AI-Coach.wiki`: коммит роли B `1f08f25a61b44f021138a8541ee8d79b2fadd48d` (поверх `c420921`), запушен в `origin/master`; финальный HEAD с коммитом манифестов — `8b94c7e8e700bc84271d410e3556435b17e5ed0e`.
- `AI-Coach-web`: локальный `master` `f8c2196d6eb22f6c9ca8b522f6450a51e56907e1` (push не выполнен — 403).
