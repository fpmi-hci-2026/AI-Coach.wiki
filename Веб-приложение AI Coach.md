# Веб-приложение AI Coach

> ⚠️ Страница описывает состояние на дату ЛР7. Актуальные цифры и архитектура — [[Лабораторная-8]], [[Лабораторная-9]], [[lr8/architecture|Архитектура ЛР8]].

Страница подробно описывает веб-приложение `AI-Coach-web`, созданное в ходе лабораторной работы «Разработка API и серверной части приложения». Краткий отчёт — на странице [[Лабораторная-7]].

---

## 1. Скриншоты работающего интерфейса

Скриншоты сняты с веб-приложения, развёрнутого на Vercel: [https://ai-coach-web-tau.vercel.app](https://ai-coach-web-tau.vercel.app).

![Главная страница веб-приложения](lr7/screenshots/live-web-home.png)

*Рисунок 1. Лендинг веб-приложения (`/`) на Vercel: hero-блок, описание возможностей, кнопки входа и регистрации, карточки преимуществ.*

![Страница входа](lr7/screenshots/live-web-login.png)

*Рисунок 2. Страница входа (`/login`): поля e-mail и пароля, валидация, ссылка на регистрацию.*

![Страница регистрации](lr7/screenshots/live-web-register.png)

*Рисунок 3. Страница регистрации (`/register`): имя, e-mail, пароль с подсказкой о минимальной длине 8 символов.*

![Страница входа на мобильном разрешении](lr7/screenshots/live-web-login-375.png)

*Рисунок 4. Адаптивная верстка страницы входа на Vercel при ширине окна 375 px.*

---

## 2. Архитектура веб-приложения

![Архитектура веб-приложения](lr7/web-architecture.svg)

*Рисунок 5. Архитектура веб-приложения: маршруты Next.js → компоненты и библиотеки → REST API backend; дизайн-система и доступность.*

### 2.1. Маршруты и экраны

| Маршрут | Назначение | Ключевые элементы |
| --- | --- | --- |
| `/` | Лендинг | Hero-блок, блок «Что умеет AI Coach», CTA «Начать бесплатно», «Открыть каталог» |
| `/login` | Вход | Поля e-mail и пароля, валидация, обработка `400/401/422/429`, перенаправление на `next` или `/catalog`, ссылка на регистрацию |
| `/register` | Регистрация | Имя, e-mail, пароль 8–128 символов, валидация, сообщение о дубликате e-mail, ссылка на вход |
| `/catalog` | Каталог упражнений (защищённый маршрут) | Поиск по названию, фильтры «группа мышц», «инвентарь», «уровень», «тип», пагинация по 12, счётчик `Content-Range`, состояния загрузки/ошибки/пустого списка |
| `/generator`, `/history`, `/profile`, `/admin` | Защищённые маршруты личного кабинета | Проверка сессии и роли `admin`; отображение состояния загрузки сессии и запрета доступа |

### 2.2. Компоненты и библиотеки

| Файл | Назначение |
| --- | --- |
| [AuthProvider.tsx](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/components/AuthProvider.tsx) | Хранение JWT в `localStorage` (`ai-coach.access_token`), вход, регистрация, восстановление сессии через `GET /api/users/me`, выход |
| [ProtectedRoute.tsx](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/components/ProtectedRoute.tsx), [ProtectedShell.tsx](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/components/ProtectedShell.tsx) | Защита маршрутов: редирект неавторизованного пользователя на `/login?next=…`, проверка роли `admin`, состояние загрузки сессии |
| [AppShell.tsx](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/components/AppShell.tsx) | Адаптивная оболочка: фиксированная шапка, навигация, имя пользователя, кнопка выхода, нижняя мобильная навигация |
| [LoginForm.tsx](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/components/auth/LoginForm.tsx), [RegisterForm.tsx](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/components/auth/RegisterForm.tsx) | Формы аутентификации с валидацией, состояниями загрузки и ошибок, `aria-invalid`, `aria-describedby`, `role="alert"` |
| [CatalogView.tsx](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/components/catalog/CatalogView.tsx) | Каталог упражнений: поиск, фильтры из `form-data`, пагинация `skip/limit`, `AbortController`, состояния загрузки/ошибки/пустого списка, `data-testid` |
| [client.ts](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/lib/api/client.ts), [types.ts](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/lib/api/types.ts) | Типизированный API-клиент по замороженному контракту: system, auth/profile/password-reset, workouts, exercises, admin CRUD, оборудование |
| [validation.ts](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/lib/validation.ts), [errors.ts](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/lib/auth/errors.ts), [storage.ts](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/lib/auth/storage.ts) | Валидация e-mail/имени/пароля (8–128), сообщения об ошибках по `detail` backend, безопасная работа с `localStorage` |
| [globals.css](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/src/app/globals.css) | Дизайн-токены, типографика Inter Variable, адаптивность, доступность |

---

## 3. Дизайн-система и доступность

Дизайн-токены перенесены из Style Guide, созданного в лабораторной работе «Проектирование прототипа приложения», в CSS custom properties. Подробная спецификация — в [docs/design-system.md](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/docs/design-system.md).

| Токен / пара | Значение | Контраст | Применение |
| --- | --- | --- | --- |
| `--color-primary-600` | `#2563EB` | 5,17:1 с `#FFF` | Основные кнопки, активные элементы |
| `--color-primary-700` | `#1D4ED8` | 6,70:1 с `#FFF` | Hover, ссылки, фокус |
| `--color-primary-800` | `#1E40AF` | 7,15:1 на `#DBEAFE` | Заголовки плашек, активные вкладки |
| `--color-success-600` | `#15803D` | 5,02:1 с `#FFF` | Кнопки и бейджи успеха (исправлено с `#16A34A`, 3,30:1) |
| `--color-success-700` | `#166534` | 6,49:1 на `#DCFCE7` | Текст success-бейджей |
| `--color-danger-600` | `#DC2626` | 4,83:1 с `#FFF` | Ошибки, опасные действия |
| `--color-text` | `#111827` | 17,74:1 с `#FFF` | Основной текст |
| `--color-text-secondary` | `#6B7280` | 4,83:1 с `#FFF`, 4,63:1 на `#F9FAFB` | Подписи метаданных |
| `--tap-target` | `44px` | — | Минимальная область кнопок, полей и ссылок навигации |

**Доступность и адаптивность:**

- видимый `:focus-visible` (`outline: 3px solid #1D4ED8`, `outline-offset: 2px`), skip-link «Перейти к основному содержимому»;
- `prefers-reduced-motion: reduce` отключает анимации и переходы;
- mobile-first: фиксированная шапка `position: sticky`, нижняя навигация с `env(safe-area-inset-bottom)`, на ширине от 900 px — горизонтальная навигация в шапке;
- размеры шрифтов через `clamp()`, сетки каталога и фильтров на CSS Grid (`auto-fill/auto-fit`, `minmax(min(100%, …), 1fr)`), `overflow-x: clip`;
- семантика: `header/main/nav/section/article`, один `h1` на страницу, `h2/h3` по иерархии, связанные `label`/`input`, `aria-invalid`, `aria-describedby`, `aria-live`, `aria-busy`, `aria-current`, декоративные иконки `aria-hidden`.

---

## 4. Проверки

| Проверка | Результат |
| --- | --- |
| `npm run typecheck` | 0 ошибок |
| `npm run lint` | 0 ошибок и предупреждений |
| `npm run test` | 4 файла, **35 passed**: API-клиент (17), валидация (10), авторизация/ошибки/хранилище (6), подписи (2) |
| `npm run test:coverage` | покрытие `src/lib/**`: statements 99,66 %, branches 98,79 %, functions 100 %, lines 99,66 %; порог 60 % в `vitest.config.ts` |
| `npm run build` | успешно, 11 маршрутов |
| CI web | run [50079193232](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/50079193232) на `master` = `fababff` — **success** (`quality`, `sonar`, `build`; шаг Sonar-сканирования пропущен без секретов) |
| Облачное развёртывание | Vercel: [https://ai-coach-web-tau.vercel.app](https://ai-coach-web-tau.vercel.app) — HTTP 200; `NEXT_PUBLIC_API_URL` указывает на Render backend; CORS с доменом Vercel подтверждён (`Access-Control-Allow-Origin`, `Access-Control-Expose-Headers: Content-Range`) | скриншоты раздела 1; проверка `curl` |

**CI web** ([.github/workflows/ci.yml](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/.github/workflows/ci.yml)):

1. `quality` — `npm ci`, `typecheck`, `lint`, `test:coverage`, публикация артефакта `coverage`;
2. `sonar` — `needs: quality`; скачивает покрытие и при наличии секретов `SONAR_TOKEN`/`SONAR_HOST_URL` запускает `SonarSource/sonarqube-scan-action@v5` с `sonar.qualitygate.wait=true`; в последнем прогоне секреты не заданы — шаг сканирования пропущен;
3. `build` — `needs: [quality, sonar]`; `npm ci`, `npm run build` (сборка выполняется только после проверки качества и тестов).

---

## 5. Локальный запуск

```powershell
cd AI-Coach-web
npm ci
npm run typecheck
npm run lint
npm run test:coverage
npm run build
npm run dev   # http://localhost:3000, NEXT_PUBLIC_API_URL=http://localhost:8000
```

Документация репозитория: [README web](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/README.md), [docs/infra.md](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/docs/infra.md), [docs/design-system.md](https://github.com/fpmi-hci-2026/AI-Coach-web/blob/master/docs/design-system.md).

---

**Связанные страницы:** [[Лабораторная-7]] · [[Backend и REST API]] · [[Мобильное приложение AI Coach]] · [[Инфраструктура и CI AI Coach]] · [[Руководство по стилям Style Guide (ЛР5)|Руководство по стилям Style Guide]]
