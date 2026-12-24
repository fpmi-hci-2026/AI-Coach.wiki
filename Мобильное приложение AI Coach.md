# Мобильное приложение AI Coach

> ⚠️ Страница описывает состояние на дату ЛР7. Актуальные цифры и архитектура — [[Лабораторная-8]], [[Лабораторная-9]], [[lr8/architecture|Архитектура ЛР8]].

Страница подробно описывает мобильное приложение `AI-Coach-mobile`, созданное в ходе лабораторной работы «Разработка API и серверной части приложения». Краткий отчёт — на странице [[Лабораторная-7]].

![Архитектура мобильного приложения](lr7/mobile-architecture.svg)

*Рисунок 1. Архитектура мобильного приложения: точка входа и провайдеры → экраны → слой данных и безопасного хранения → REST API.*

---

## 1. Технологический стек

| Компонент | Реализация |
| --- | --- |
| Платформа | Expo `~58.0.23`, React Native `0.88.1`, React 19 |
| Язык | TypeScript, проверка `tsc --noEmit` |
| Навигация | Splash → вход/регистрация → нижние вкладки личности |
| API-клиент | Типизированный HTTP-клиент по замороженному контракту OpenAPI |
| Хранение JWT | `expo-secure-store` (Keychain на iOS, Android Keystore), ключ `ai-coach.access_token`, fallback в память при недоступности нативного модуля |
| Тесты | Vitest: API-клиент, валидация, хранилище токена, дизайн-токены |
| Дизайн | Токены Style Guide: primary `#2563EB` (5,17:1), success `#15803D` (5,02:1), danger `#DC2626` (4,83:1), тач-цели ≥ 44 px (48 px в режиме 55+), масштаб шрифтов 1,16× |

---

## 2. Структура проекта и экраны

| Файл / экран | Назначение |
| --- | --- |
| [App.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/App.tsx) | Точка входа: `ThemeProvider` → `AuthProvider` → `RootNavigator` |
| [src/navigation/AppNavigator.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/navigation/AppNavigator.tsx) | Навигация: splash-экран, стек входа/регистрации, нижние вкладки |
| [src/api/client.ts](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/api/client.ts), [src/api/index.ts](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/api/index.ts) | API-клиент: `register`, `login` (form-urlencoded), `me`, `PUT /api/users/me/profile`, password-reset/confirm, `form-data`, `exercises`, карточка упражнения; Bearer-токен, `ApiError` с `detail` |
| [src/auth/AuthContext.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/auth/AuthContext.tsx), [src/auth/tokenStorage.ts](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/auth/tokenStorage.ts) | Восстановление сессии через `GET /api/users/me`, вход, регистрация, выход, обновление профиля, обработка `401` |
| [src/storage/secureStorage.ts](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/storage/secureStorage.ts) | Обёртка `expo-secure-store` с безопасным fallback |
| [src/screens/LoginScreen.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/screens/LoginScreen.tsx) | Вход: валидация e-mail и пароля, показ/скрытие пароля, состояния загрузки и ошибок (400/401/422/429/сеть), запрос восстановления пароля |
| [src/screens/RegisterScreen.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/screens/RegisterScreen.tsx) | Регистрация: имя, e-mail, пароль 8–128, подтверждение пароля, обработка ошибок API |
| [src/screens/CatalogScreen.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/screens/CatalogScreen.tsx) | Каталог: поиск с задержкой 300 мс, фильтры `body_part/equipment/level/type` из `form-data`, пагинация «Показать ещё» (по 10, общее число из `Content-Range`), состояния загрузки/ошибки/пустого списка |
| [src/screens/ExerciseDetailsScreen.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/screens/ExerciseDetailsScreen.tsx) | Карточка упражнения `GET /api/exercises/{id}`: описание, метаданные, параметры безопасности из `features` (`Spine_Load`, `Knee_Load`, `Overhead_Mvmt`) |
| [src/screens/ProfileScreen.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/screens/ProfileScreen.tsx) | Профиль: уровень, инвентарь и ограничения из справочников, сохранение через `PUT /api/users/me/profile`, сообщения об успехе/ошибке, выход, переключатель крупного шрифта 55+ |
| [src/theme/tokens.ts](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/theme/tokens.ts), [src/theme/ThemeContext.tsx](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/theme/ThemeContext.tsx) | Дизайн-токены и контекст темы, переключатель режима 55+ |
| [src/hooks/useFormData.ts](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/hooks/useFormData.ts) | Загрузка `/api/workouts/form-data` с состояниями loading/error/reload |
| [src/utils/validation.ts](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/utils/validation.ts), [src/utils/labels.ts](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/src/utils/labels.ts) | Валидация форм, форматирование ошибок API, русские подписи справочников |
| [src/components/](https://github.com/fpmi-hci-2026/AI-Coach-mobile/tree/master/src/components/) | `ExerciseCard` и UI-примитивы: `Button`, `TextField`, `Chip`, `Card`, `AlertBanner`, `Screen`, `LoadingState` |

---

## 3. Проверки

| Проверка | Результат |
| --- | --- |
| `npm test` | 4 файла, **24 passed** (API-клиент, валидация, хранилище токена, дизайн-токены) |
| `npm run typecheck` | 0 ошибок |
| `npx expo export --platform android` | production-бандл собран (644 модуля, Hermes-бандл) |
| CI mobile | run [50047995341](https://github.com/fpmi-hci-2026/AI-Coach-mobile/actions/runs/50047995341) на `master` = `d6f42aa` — **success** |

**CI mobile** ([.github/workflows/ci.yml](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/.github/workflows/ci.yml)):

1. `typecheck` — `npm ci`, `npm test`, `npm run typecheck`;
2. `sonar` — `needs: [typecheck]`, запуск `SonarSource/sonarqube-scan-action@v5` с `-Dsonar.qualitygate.wait=true` при наличии секретов `SONAR_TOKEN`/`SONAR_HOST_URL`; в последнем прогоне секреты не заданы — шаг сканирования пропущен.

---

## 4. Локальный запуск

```powershell
cd AI-Coach-mobile
npm ci
npm test
npm run typecheck
npx expo export --platform android
npm start
```

Переменная окружения `EXPO_PUBLIC_API_URL`:

- iOS-симулятор: `http://localhost:8000`;
- Android-эмулятор: `http://10.0.2.2:8000`;
- физическое устройство: `http://<IP-компьютера-в-локальной-сети>:8000`.

Документация репозитория: [README mobile](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/README.md), [docs/infra.md](https://github.com/fpmi-hci-2026/AI-Coach-mobile/blob/master/docs/infra.md).

---

**Связанные страницы:** [[Лабораторная-7]] · [[Backend и REST API]] · [[Веб-приложение AI Coach]] · [[Инфраструктура и CI AI Coach]]
