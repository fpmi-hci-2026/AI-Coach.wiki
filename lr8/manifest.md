# Манифест ЛР8 (роль B)

**Дата:** 2026-12-15, Спринт 0
**Исполнитель:** роль B, git-идентичность `An3step <an3step@gmail.com>`

## Хеши репозиториев

| Репозиторий | Коммит на входе | Коммит после Спринта 0 | Кто менял |
| ----------- | --------------- | ---------------------- | --------- |
| `AI-Coach-web` | `e2f5bd33361c11156067228ffb453248654624c7` | `f8c2196d6eb22f6c9ca8b522f6450a51e56907e1` (локально) | роль B |
| `AI-Coach-backend` | `296d99a4fd2ec81e1283a867c2eb2c41420bcda5` | `96215a7e1bc5b428bca0d377e3b65aa6551e226c` | роль A |
| `AI-Coach-mobile` | `1cf780b199dbefcecd657895701eddb60f023abb` | `7762543` (по журналу A) | роль A |
| `AI-Coach.wiki` | `03ea27a5...` → pull `c4209215...` | коммит роли B `1f08f25a61b44f021138a8541ee8d79b2fadd48d` (запушен; финальный HEAD с манифестами `8b94c7e...`) | роль B (и `lr7/backend-prompt-journal.md` — роль A) |

## Коммиты роли B, относящиеся к ЛР8 (`AI-Coach-web`)

| Коммит | Сообщение | Автор | Артефакты |
| ------ | --------- | ----- | --------- |
| `d7f194d` | LR8: add design tokens and base styles | An3step | `src/app/globals.css`, `layout.tsx`, `icon.svg`, `not-found.tsx`, `docs/design-system.md` |
| `1a71428` | LR8: add catalog screen with filters and pagination | An3step | `src/components/catalog/CatalogView.tsx`, `src/app/catalog/page.tsx` |
| `36119e5` | LR7: sync web API client with frozen contract (затрагивает фильтры каталога) | An3step | `CatalogView.tsx` (`levels/types` из `form-data`), `labels.ts` (`None`) |
| merge-коммиты | `f1b9b32`, `65b61d5`, `f8c2196` | An3step | интеграция в локальный `master` |

## Коммиты роли B в wiki

- `1f08f25a61b44f021138a8541ee8d79b2fadd48d` — `LR8: add web report draft, manifest, questions and prompt journal` (в составе общего коммита Спринта 0).

## Вклад и проверки

| Требование ЛР8 (web-часть) | Артефакт | Проверка |
| -------------------------- | -------- | -------- |
| Дизайн-токены, CSS custom properties, Inter, `clamp()` | `src/app/globals.css`, `docs/design-system.md` | `npm run build`; сверка со Style Guide ЛР5 |
| Контраст зелёного ≥ 4,5:1 | `--color-success-600: #15803d` (5,02:1 с белым) | Расчёт WCAG 2.1; таблица в `docs/design-system.md` |
| Тач-цели ≥ 44 px, focus-visible, reduced-motion, safe-area | `globals.css` | Ревью CSS |
| Адаптивная оболочка, фиксированная шапка/нижняя навигация | `AppShell.tsx`, `globals.css` | `npm run build`, HTTP-проверка страниц |
| Каталог с поиском/фильтрами/пагинацией и состояниями | `CatalogView.tsx` | 35 unit-тестов web; `npm run typecheck`, `npm run lint` — 0 ошибок |
| Базовый favicon/иконка | `src/app/icon.svg` | `npm run build` |

## Что не сделано (честно)

- Основные экраны ЛР8 (генератор, выполнение, история, профиль, админка, ИИ-помощник) — Спринты 1–2.
- Lighthouse mobile ≥ 90, W3C, скриншоты Chrome/Firefox/Edge и разрешений 320–1920 — не проводились.
- Push в GitHub и облачный деплой — не выполнены (403 на push; Vercel — после backend A).

## Выходной хеш

- `AI-Coach-web`: локальный `master` `f8c2196d6eb22f6c9ca8b522f6450a51e56907e1` (не запушен).
- `AI-Coach.wiki`: коммит `1f08f25a61b44f021138a8541ee8d79b2fadd48d` (запушен в `origin/master`; финальный HEAD с манифестами — `8b94c7e...`).
