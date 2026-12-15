# ЛР8 — web-раздел отчёта (черновик, роль B)

**Дата:** 2026-12-15, Спринт 0.
**Репозиторий:** `AI-Coach-web` (локальный `master` после merge ветки `lr7/web-auth-catalog`; push не выполнен — 403, см. `lr7/questions.md`).
**Документация дизайн-системы:** `AI-Coach-web/docs/design-system.md`.

## Что сделано именно в ЛР8 (роль B, Спринт 0)

| Требование методички ЛР8 | Что сделано | Путь/ссылка | Проверка/доказательство | Коммит/автор |
| --- | --- | --- | --- | --- |
| Mobile-first, meta viewport, CSS Grid/Flexbox, media queries | `viewport` с `viewport-fit=cover`, mobile-first стили, Grid/Flexbox, breakpoint 900px, фиксированная шапка + нижняя навигация на мобильных | `AI-Coach-web/src/app/layout.tsx`, `src/app/globals.css`, `src/components/AppShell.tsx` | `npm run build`; разметка `data-testid`; HTTP-проверка | `d7f194d`, `6932738` / An3step |
| Единая стилевая система, CSS custom properties | Токены Style Guide ЛР5 перенесены в `:root` (цвета, типографика, отступы 8pt, радиусы, тени, тач-цели) | `src/app/globals.css`, `docs/design-system.md` | Сверка с [Руководством по стилям Style Guide (ЛР5)](../Руководство%20по%20стилям%20Style%20Guide%20%28ЛР5%29.md) | `d7f194d` / An3step |
| Контраст текста ≥ 4.5:1 | Исправлен зелёный: `#16A34A` (3,30:1) → `--color-success-600: #15803D` (5,02:1 с белым); проверены пары primary/success/danger/muted/warning | `globals.css`, `docs/design-system.md` | Расчёт WCAG 2.1 вручную (таблица в docs) | `d7f194d` / An3step |
| Резиновая типографика `clamp()`, Inter/fallback | Подключён локальный пакет `@fontsource-variable/inter` (без внешней сети в рантайме), системный fallback, размеры через `clamp()` | `src/app/layout.tsx`, `globals.css` | `npm run build` | `d7f194d` / An3step |
| Отсутствие горизонтального скролла 320–1920 | `overflow-x: clip` у body, `minmax(min(100%, …), 1fr)` в сетках, `min-width: 0`, длинные строки `overflow-wrap: anywhere` | `globals.css`, `CatalogView.tsx` | CSS-ревью; проверка в браузере на 320–1920 — **ещё не проводилась** | `d7f194d`, `1a71428` / An3step |
| Тач-цели ≥ 44×44 px, safe-area | `--tap-target: 44px` для кнопок/полей/ссылок навигации; `env(safe-area-inset-top/bottom)` в шапке, нижней навигации, auth/landing | `globals.css` | CSS-ревью | `d7f194d` / An3step |
| Клавиатура, focus-visible | Skip-link, глобальный `:focus-visible` (`outline: 3px solid #1D4ED8`), видимый фокус полей, нативные `button/link/select` | `globals.css`, `AppShell.tsx`, формы | CSS/разметка; axe-проверка — в ЛР9 | `d7f194d`, `6932738` / An3step |
| `prefers-reduced-motion` | Отключение анимаций/переходов/transform, остановка spinner | `globals.css` | CSS-ревью | `d7f194d` / An3step |
| Семантика и ARIA, `label`/`input`, alt, h1–h3 | Один H1 на страницу, иерархия H2/H3, связанные label, `aria-invalid`, `aria-describedby`, `role=alert`, `aria-live`, `aria-busy`, `aria-current`, декоративные иконки `aria-hidden` | страницы/компоненты | `npm run build`, lint | `6932738`, `1a71428` / An3step |
| Адаптивная графика, иконки Lucide | Пакет `lucide-react`, размеры 16/18/20/22/24, SVG-иконка приложения `src/app/icon.svg` | `src/app/icon.svg`, компоненты | `npm run build` | `d7f194d`, `6932738` / An3step |
| Интеграция с API, состояния загрузки/ошибок/аутентификации | API-клиент по замороженному контракту, JWT-сессия, каталог с loading/error/empty/retry, пагинацией и фильтрами (`levels/types` из `form-data`) | `src/lib/api/`, `src/components/catalog/` | 35 unit-тестов; 100 % строк покрытия `src/lib/**` | `6932738`, `1a71428`, `36119e5` / An3step |
| Логотип/favicon | Базовый SVG-знак приложения `src/app/icon.svg` (Next автоматически отдаёт favicon); финальный логотип — Спринт 3 по плану | `AI-Coach-web/src/app/icon.svg` | `next build` | `d7f194d` / An3step |

## Архитектура клиентской части (Спринт 0)

- Next.js App Router, статические/клиентские страницы; `AuthProvider` в корневом layout.
- Слои: `src/lib/api` (типы контракта и fetch-обёртка с `ApiError`), `src/lib/auth` (localStorage-токен, тексты ошибок), `src/lib/validation.ts` (валидация форм), `src/components` (UI).
- Защита маршрутов: `ProtectedShell` → `ProtectedRoute` (проверка сессии, редирект `/login?next=…`, проверка роли для `/admin`); `AppShell` — адаптивная оболочка.
- Каталог: `CatalogView` загружает `form-data` для фильтров и `GET /api/exercises` с `q/body_part/equipment/level/type/skip/limit`; `AbortController` отменяет устаревшие запросы; общее число берётся из `Content-Range`; 401 завершает сессию.

## Проверки

| Проверка | Результат |
| -------- | --------- |
| `npm run build` | успешно, 11 маршрутов |
| `npm run lint` | 0 errors / 0 warnings |
| `npm run typecheck` | 0 ошибок |
| `npm run test:coverage` | 35 тестов passed; покрытие `src/lib/**` 99,66 % строк, 98,79 % ветвей |
| Контраст ключевых пар | рассчитан по WCAG 2.1, таблица в `docs/design-system.md` |
| Lighthouse mobile ≥ 90 | **не проводилось** (основные экраны ещё не готовы) |
| W3C Validator без ошибок | **не проводилось** |
| Скриншоты Chrome/Firefox/Edge и разрешений | **не проводились** |

## Что не сделано и границы

- **Не сделано (честно):** экраны генератора/плана, выполнения с таймером, оценки/замены, истории, статистики, профиля, админки, ИИ-помощника; полная адаптивность всех экранов 320–1920; Lighthouse/W3C; скриншоты браузеров; финальный логотип; облачный запуск web; push в GitHub (403); сквозной сценарий с реальным backend (backend ещё не готов у роли A).
- **Не входит в роль B и не делалось:** backend (`AI-Coach-backend/**`), mobile (`AI-Coach-mobile/**`), MCP, PostgreSQL-миграции, импорт датасета.
- **Осталось:** Спринты 1–3 по плану — основные экраны web, интеграция, адаптивность, доступность, Lighthouse/W3C, скриншоты, отчёт ЛР8.
