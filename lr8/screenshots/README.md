# Скриншоты ЛР8

Актуальные скриншоты работающего веб-приложения AI Coach (`AI-Coach-web`, коммит `0c44dba` + исправления `71565ad`), снятые 23.12.2026 через Playwright из `AI-Coach-web/e2e` на локальном production-стенде `AI-Coach-web/e2e/docker-compose.e2e.yml` (PostgreSQL 16 + FastAPI backend :8000 + Next.js standalone web :3000). Сценарий прошёл все шаги: вход → каталог → генерация плана (`Quadriceps`/`Glutes`, 45 мин) → XAI-модалка → выполнение → оценка 8/10 → замена упражнения → завершение → история → профиль → ИИ-помощник → админка; не-администратор на `/admin` получает экран 403. Ошибок JS/консоли в сценарии — 0 (`checks/browser-scenarios.json`).

## Основные экраны (Chromium, 1440×900)

![Главная страница](home-1440.png)

*Главная страница (`/`), 1440×900.*

![Каталог упражнений](catalog-1440.png)

*Каталог упражнений (`/catalog`): поиск, фильтры, пагинация.*

![Генератор: анкета](generator-form-1440.png)

*Генератор тренировки (`/generator`): анкета.*

![Генератор: план и safety](generator-plan-1440.png)

*Генератор: сгенерированный план, сводка безопасности и XAI у упражнений.*

![XAI-модалка](generator-xai-1440.png)

*Модалка «Почему рекомендовано?» (XAI).*

![Выполнение тренировки](workout-1440.png)

*Выполнение тренировки (`/workout/1`): активное упражнение, таймер, оценка, пропуск, замена.*

![Выполнение после замены](workout-after-replace-1440.png)

*Выполнение тренировки после замены упражнения.*

![История тренировок](history-1440.png)

*История и статистика (`/history`).*

![Профиль](profile-1440.png)

*Профиль (`/profile`).*

![Админка](admin-1440.png)

*Админка (`/admin`, роль `admin`).*

![ИИ-помощник](assistant-1440.png)

*ИИ-помощник по MCP (`/assistant`).*

## Адаптивность (Chromium, 375×812 и другие разрешения)

![Главная 320](home-320.png)

*Главная страница на 320 px (после исправления переполнения шапки в `71565ad`).*

![Главная 375](home-375.png)

*Главная страница на 375 px.*

![Главная 768](home-768.png)

*Главная страница на 768 px.*

![Главная 1920](home-1920.png)

*Главная страница на 1920 px.*

![Генератор план 375](generator-plan-375.png)

*Сгенерированный план на 375 px.*

![Выполнение 375](workout-375.png)

*Выполнение тренировки на 375 px.*

![История 375](history-375.png)

*История на 375 px.*

![Профиль 375](profile-375.png)

*Профиль на 375 px.*

![ИИ-помощник 375](assistant-375.png)

*ИИ-помощник на 375 px.*

![Админка 375](admin-375.png)

*Админка на 375 px.*

![Запрет доступа 375](admin-forbidden-375.png)

*Экран 403 при открытии `/admin` пользователем без роли `admin`.*

## Другие браузеры (1440×900)

![Главная Firefox](home-1440-firefox.png)

*Главная страница в Firefox.*

![Генератор план Firefox](generator-plan-1440-firefox.png)

*План тренировки в Firefox.*

![Главная Edge](home-1440-edge.png)

*Главная страница в Microsoft Edge.*

![Генератор план Edge](generator-plan-1440-edge.png)

*План тренировки в Microsoft Edge.*

## Полный перечень файлов (36)

| Группа | Файлы |
| --- | --- |
| Главная (Chromium) | `home-320.png`, `home-375.png`, `home-768.png`, `home-1440.png`, `home-1920.png` |
| Вход/регистрация (Chromium) | `login-1440.png`, `login-375.png`, `register-1440.png`, `register-375.png` |
| Каталог (Chromium) | `catalog-1440.png`, `catalog-375.png` |
| Генератор (Chromium) | `generator-form-1440.png`, `generator-plan-1440.png`, `generator-plan-375.png`, `generator-xai-1440.png` |
| Выполнение (Chromium) | `workout-1440.png`, `workout-after-replace-1440.png`, `workout-375.png` |
| История/профиль/помощник (Chromium) | `history-1440.png`, `history-375.png`, `profile-1440.png`, `profile-375.png`, `assistant-1440.png`, `assistant-375.png` |
| Админка (Chromium) | `admin-1440.png`, `admin-768.png`, `admin-375.png`, `admin-forbidden-375.png` |
| Firefox | `home-1440-firefox.png`, `login-1440-firefox.png`, `catalog-1440-firefox.png`, `generator-plan-1440-firefox.png`, `assistant-1440-firefox.png` |
| Microsoft Edge | `home-1440-edge.png`, `login-1440-edge.png`, `generator-plan-1440-edge.png` |

Скриншоты mobile-приложения на реальном устройстве/эмуляторе отсутствуют: в окружении нет эмулятора; проверки mobile — модульные тесты, typecheck и Android-экспорт в CI.

Ранее опубликованные скриншоты ЛР7 (Vercel) доступны в каталоге [`lr7/screenshots/`](../../lr7/screenshots/) и на странице [Веб-приложение AI Coach](../../Веб-приложение%20AI%20Coach.md).
