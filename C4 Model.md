# C4 Model (Задание 7)

**Проект:** AI-фитнес-ассистент.
**Задание 7:** описать архитектуру системы с использованием подхода C4 Model.
**Инструмент:** библиотека **C4-PlantUML** (`!include <C4/C4_Context>`, `<C4/C4_Container>`, `<C4/C4_Component>`, `<C4/C4_Deployment>`) — рекомендуемый способ; дополнительно каждая диаграмма приведена в нотации Mermaid.
**Связанные файлы:** [[Лабораторная-3]], [[Диаграммы компонентов]], [[Диаграмма развертывания]], [[Event Storming]], [[Схема базы данных]].

Уровни C4: **1 — Context**, **2 — Container**, **3 — Component**, **4 — Code**.

---

## Уровень 1. System Context (контекст)

Показывает систему как «чёрный ящик» и её связи с пользователями и внешними системами.

### PlantUML

```plantuml
@startuml
!include <C4/C4_Context>
LAYOUT_WITH_LEGEND()

title Диаграмма контекста (C4, уровень 1) — AI-фитнес-ассистент

Person(user, "Пользователь", "Занимается по персонализированному плану (веб/мобильное)")
Person(admin, "Администратор / методист", "Ведёт справочники и настраивает модель")

System(system, "AI-фитнес-ассистент", "Генерирует персонализированные и безопасные планы тренировок: веб + мобильное приложение над общим REST API")

System_Ext(tracker, "Фитнес-трекер", "Google Fit / Apple Health — синхронизация активности")
System_Ext(payment, "Платёжный провайдер", "Оплата подписки")

Rel(user, system, "Заполняет анкету, генерирует план, оценивает упражнения", "HTTPS")
Rel(admin, system, "Управляет справочниками и весами модели", "HTTPS")
Rel(system, tracker, "Синхронизирует активность", "HTTPS API")
Rel(system, payment, "Инициирует оплату подписки", "HTTPS API")
@enduml
```

### Mermaid

```mermaid
C4Context
  title Диаграмма контекста (C4, уровень 1) — AI-фитнес-ассистент
  Person(user, "Пользователь", "Занимается по персонализированному плану")
  Person(admin, "Администратор/методист", "Ведёт справочники и настраивает модель")
  System(system, "AI-фитнес-ассистент", "Генерирует персонализированные и безопасные планы тренировок (веб + мобильное)")
  System_Ext(tracker, "Фитнес-трекер", "Google Fit / Apple Health")
  System_Ext(payment, "Платёжный провайдер", "Оплата подписки")
  Rel(user, system, "Заполняет анкету, генерирует план, оценивает упражнения", "HTTPS")
  Rel(admin, system, "Управляет справочниками и весами модели", "HTTPS")
  Rel(system, tracker, "Синхронизирует активность", "HTTPS API")
  Rel(system, payment, "Инициирует оплату подписки", "HTTPS API")
  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

---

## Уровень 2. Container (контейнеры)

Показывает крупные исполняемые/развёртываемые единицы: веб-приложение, мобильное приложение, REST API, базу данных.

### PlantUML

```plantuml
@startuml
!include <C4/C4_Container>
LAYOUT_WITH_LEGEND()

title Диаграмма контейнеров (C4, уровень 2) — AI-фитнес-ассистент

Person(user, "Пользователь", "Веб / мобильное")
Person(admin, "Администратор / методист", "Веб")

System_Boundary(c1, "AI-фитнес-ассистент") {
  Container(web, "Веб-приложение", "React / Next.js", "Генерация, профиль, история, каталог")
  Container(adminui, "Панель администратора", "react-admin", "CRUD справочников и настроек модели")
  Container(mobile, "Мобильное приложение", "React Native", "Быстрая генерация, выполнение, оценка; офлайн-кэш плана")
  Container(api, "REST API", "Python / FastAPI", "Бизнес-логика, безопасность, генерация планов")
  ContainerDb(db, "База данных", "PostgreSQL", "Пользователи, упражнения, история, справочники (JSONB)")
}

System_Ext(tracker, "Фитнес-трекер", "Google Fit / Apple Health")
System_Ext(payment, "Платёжный провайдер", "Оплата подписки")

Rel(user, web, "Использует", "HTTPS")
Rel(user, mobile, "Использует", "HTTPS")
Rel(admin, adminui, "Использует", "HTTPS")
Rel(web, api, "Вызывает", "REST/JSON")
Rel(mobile, api, "Вызывает", "REST/JSON")
Rel(adminui, api, "Вызывает", "REST/JSON, Content-Range")
Rel(api, db, "Читает/пишет", "SQL/TCP 5432")
Rel(api, tracker, "Синхронизирует активность", "HTTPS API")
Rel(web, payment, "Оплата подписки", "HTTPS")
@enduml
```

### Mermaid

```mermaid
C4Container
  title Диаграмма контейнеров (C4, уровень 2) — AI-фитнес-ассистент
  Person(user, "Пользователь", "Веб / мобильное")
  Person(admin, "Администратор/методист", "Веб")

  Container_Boundary(c1, "AI-фитнес-ассистент") {
    Container(web, "Веб-приложение", "React/Next.js", "Генерация, профиль, история, каталог")
    Container(adminui, "Панель администратора", "react-admin", "CRUD справочников и настроек")
    Container(mobile, "Мобильное приложение", "React Native", "Генерация, выполнение, оценка, офлайн-кэш")
    Container(api, "REST API", "Python/FastAPI", "Бизнес-логика, JWT, генерация планов")
    ContainerDb(db, "База данных", "PostgreSQL", "Пользователи, упражнения, история, справочники (JSONB)")
  }

  System_Ext(tracker, "Фитнес-трекер", "Google Fit / Apple Health")
  System_Ext(payment, "Платёжный провайдер", "Оплата подписки")

  Rel(user, web, "Использует", "HTTPS")
  Rel(user, mobile, "Использует", "HTTPS")
  Rel(admin, adminui, "Использует", "HTTPS")
  Rel(web, api, "Вызывает", "REST/JSON")
  Rel(mobile, api, "Вызывает", "REST/JSON")
  Rel(adminui, api, "Вызывает", "REST/JSON")
  Rel(api, db, "Читает/пишет", "SQL")
  Rel(api, tracker, "Синхронизирует", "HTTPS API")
  Rel(web, payment, "Оплата", "HTTPS")
```

---

## Уровень 3. Component (компоненты)

Раскрывает внутреннее устройство контейнера **REST API**.

### PlantUML

```plantuml
@startuml
!include <C4/C4_Component>
LAYOUT_WITH_LEGEND()

title Диаграмма компонентов (C4, уровень 3) — контейнер «REST API»

Container(web, "Веб-приложение", "Next.js")
Container(mobile, "Мобильное приложение", "React Native")
Container(adminui, "Панель администратора", "react-admin")
ContainerDb(db, "PostgreSQL", "JSONB")

Container_Boundary(api, "REST API (FastAPI)") {
  Component(users, "Модуль users", "FastAPI Router", "Регистрация, вход (JWT), профиль /me")
  Component(workouts, "Модуль workouts", "FastAPI Router", "Формы, генерация, обратная связь, история")
  Component(adminr, "Модуль admin", "FastAPI Router", "CRUD справочников, настройки, пользователи")
  Component(security, "Безопасность", "core.security", "Хеширование bcrypt, выдача/проверка JWT")
  Component(schemas, "Слой схем", "Pydantic", "Валидация запросов и ответов")
  Component(databridge, "DataBridge", "services", "Сборка каталога в DataFrame, сложность")
  Component(safety, "SafetyFilter", "services", "Исключение противопоказанных упражнений")
  Component(recommender, "RecommenderSystem", "services", "k-NN ранжирование (косинус)")
  Component(template, "TemplateEngine", "services", "Расчёт слотов, компоновка плана")
  Component(orm, "ORM-модели", "SQLAlchemy", "Отображение объектов на таблицы")
}

Rel(web, workouts, "REST/JSON", "HTTPS")
Rel(web, users, "REST/JSON", "HTTPS")
Rel(mobile, workouts, "REST/JSON", "HTTPS")
Rel(mobile, users, "REST/JSON", "HTTPS")
Rel(adminui, adminr, "REST/JSON", "HTTPS")
Rel(users, security, "Проверяет/выдаёт токен")
Rel(workouts, security, "Проверяет токен")
Rel(adminr, security, "Проверяет роль admin")
Rel(workouts, schemas, "Валидирует")
Rel(workouts, databridge, "Использует")
Rel(workouts, safety, "Использует")
Rel(workouts, template, "Использует")
Rel(template, recommender, "Использует")
Rel(safety, databridge, "Получает данные")
Rel(recommender, databridge, "Получает данные")
Rel(orm, db, "SQL", "TCP 5432")
Rel(workouts, orm, "Читает/пишет")
Rel(adminr, orm, "Читает/пишет")
@enduml
```

### Mermaid

```mermaid
C4Component
  title Диаграмма компонентов (C4, уровень 3) — контейнер «REST API»

  Container(web, "Веб-приложение", "Next.js")
  Container(mobile, "Мобильное приложение", "React Native")
  Container(adminui, "Панель администратора", "react-admin")
  ContainerDb(db, "PostgreSQL", "JSONB")

  Container_Boundary(api, "REST API (FastAPI)") {
    Component(users, "Модуль users", "Router", "Регистрация, вход, профиль")
    Component(workouts, "Модуль workouts", "Router", "Генерация, обратная связь, история")
    Component(adminr, "Модуль admin", "Router", "CRUD справочников и настроек")
    Component(security, "Безопасность", "core.security", "bcrypt, JWT")
    Component(schemas, "Слой схем", "Pydantic", "Валидация")
    Component(databridge, "DataBridge", "services", "Каталог в DataFrame")
    Component(safety, "SafetyFilter", "services", "Фильтр безопасности")
    Component(recommender, "RecommenderSystem", "services", "k-NN")
    Component(template, "TemplateEngine", "services", "Компоновка плана")
    Component(orm, "ORM-модели", "SQLAlchemy", "Маппинг на таблицы")
  }

  Rel(web, workouts, "REST/JSON")
  Rel(web, users, "REST/JSON")
  Rel(mobile, workouts, "REST/JSON")
  Rel(mobile, users, "REST/JSON")
  Rel(adminui, adminr, "REST/JSON")
  Rel(users, security, "JWT")
  Rel(workouts, security, "JWT")
  Rel(adminr, security, "роль admin")
  Rel(workouts, schemas, "валидация")
  Rel(workouts, databridge, "данные")
  Rel(workouts, safety, "фильтр")
  Rel(workouts, template, "компоновка")
  Rel(template, recommender, "k-NN")
  Rel(orm, db, "SQL")
  Rel(workouts, orm, "чтение/запись")
  Rel(adminr, orm, "чтение/запись")
```

---

## Уровень 4. Code (код)

Раскрывает реализацию компонента **RecommenderSystem / TemplateEngine** (ядро рекомендаций).

### PlantUML

```plantuml
@startuml
skinparam classAttributeIconSize 0
title Диаграмма кода (C4, уровень 4) — ядро рекомендаций

class TemplateEngine {
  +df : DataFrame
  +weights : dict
  +recommender : RecommenderSystem
  +calculate_slots(duration, level_str) int
  +generate_workout(muscles, duration, level_val, level_str) dict
}
class RecommenderSystem {
  +df : DataFrame
  +weights : dict
  +get_recommendations(target_muscle, target_level, top_k) DataFrame
}
class SafetyFilter {
  +df : DataFrame
  +injury_mapping : dict
  +filter_data(equipment, injuries) DataFrame
}
class DataBridge {
  +get_exercises_dataframe(db) DataFrame
  -adjust_score(row) float
}

TemplateEngine *-- RecommenderSystem
TemplateEngine ..> SafetyFilter : результат
RecommenderSystem ..> DataBridge : вход
SafetyFilter ..> DataBridge : вход
@enduml
```

### Mermaid

```mermaid
classDiagram
  class TemplateEngine {
    +DataFrame df
    +dict weights
    +RecommenderSystem recommender
    +calculate_slots(duration, level_str) int
    +generate_workout(muscles, duration, level_val, level_str) dict
  }
  class RecommenderSystem {
    +DataFrame df
    +dict weights
    +get_recommendations(target_muscle, target_level, top_k) DataFrame
  }
  class SafetyFilter {
    +DataFrame df
    +dict injury_mapping
    +filter_data(equipment, injuries) DataFrame
  }
  class DataBridge {
    +get_exercises_dataframe(db) DataFrame
    +adjust_score(row) float
  }
  TemplateEngine *-- RecommenderSystem
  TemplateEngine ..> SafetyFilter : результат
  RecommenderSystem ..> DataBridge : вход
  SafetyFilter ..> DataBridge : вход
```

---

## Пояснение к модели

| Уровень | Аудитория | Ключевые элементы |
| ------- | --------- | ----------------- |
| 1. Context | все заинтересованные лица | система, пользователь, администратор, трекер, платёжный провайдер |
| 2. Container | архитекторы, разработчики | веб, мобильное, REST API, PostgreSQL, админ-панель |
| 3. Component | разработчики | модули API, безопасность, схемы, сервисы ML, ORM |
| 4. Code | разработчики ядра | `TemplateEngine`, `RecommenderSystem`, `SafetyFilter`, `DataBridge` |

**Архитектурные решения (ADR-сводка):**

1. **Клиент-серверная архитектура** с общим REST API для веб- и мобильного клиентов — переиспользование бизнес-логики.
2. **Гибридный рекомендательный движок:** детерминированный `SafetyFilter` (безопасность) + `RecommenderSystem` (k-NN, релевантность).
3. **Динамическая конфигурация (low-code):** веса модели и справочники вынесены в БД и управляются без изменения кода.
4. **Офлайн-режим мобильного клиента:** кэширование сгенерированного плана; генерация остаётся серверной.

---

**Связанные файлы:** [[Лабораторная-3]] · [[Диаграммы компонентов]] · [[Диаграмма развертывания]] · [[Event Storming]] · [[Event Modeling]]
