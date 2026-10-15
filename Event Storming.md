# Event Storming (Задание 5)

**Проект:** AI-фитнес-ассистент.
**Задание 5:** разработать спецификацию предметной области методом EventStorming на трёх уровнях (Big Picture, Process Modeling, Software Design).
**Инструмент:** нотация EventStorming реализована на языке PlantUML с помощью библиотеки `plantuml-libs` (рекомендуемый способ); дополнительно каждая диаграмма приведена в нотации Mermaid.
**Связанные файлы:** [[Лабораторная-3]], [[Event Modeling]], [[C4 Model]], [[Диаграммы классов и объектов]].

---

## 0. Легенда нотации

| Стикер | Цвет в EventStorming | Элемент PlantUML (`eventstorming/Element/...`) | Смысл |
| ------ | -------------------- | ---------------------------------------------- | ----- |
| Событие предметной области | оранжевый | `DomainEvent` | то, что уже произошло (глагол в прошедшем времени) |
| Команда | голубой | `Command` | намерение изменить состояние (повелительное наклонение) |
| Правило (политика) | сиреневый | `Policy` | автоматическая реакция: «когда событие → команда» |
| Агрегат | жёлтый | `Aggregate` | согласованная группа команд и событий |
| Модель представления | зелёный | `ReadModel` | данные, читаемые интерфейсом |
| Интерфейс | зелёный (экран) | `UserInterface` | экран/точка входа пользователя |
| Внешняя система | розовый | `System` | система вне предметной области |
| Пользователь / роль | жёлтый (мини) | `Person` | действующее лицо |
| Противоречие (hotspot) | малиновый | `Comment` | проблема, риск, вопрос |

**Временная ось** направлена слева направо; параллельные потоки располагаются друг под другом.

---

## 1. Уровень 1. Big Picture (крупномасштабное исследование)

Big Picture «выкладывает» все события предметной области в хронологическом порядке и фиксирует противоречия (hotspots), пользователей и внешние системы.

### 1.1. PlantUML (библиотека eventstorming)

```plantuml
@startuml
' нотация EventStorming из библиотеки plantuml-libs (tmorin)
!include https://raw.githubusercontent.com/tmorin/plantuml-libs/master/distribution/eventstorming/single.puml

title EventStorming — Big Picture «AI-фитнес-ассистент»

' Акторы
Person('user', 'Пользователь')
Person('newbie', 'Новичок')
Person('admin', 'Администратор /\nметодист')

' Внешние системы
System('tracker', 'Фитнес-трекер')
System('payment', 'Платёжный провайдер')
System('push', 'Push-сервис')

' ЭТАП 1. Аккаунт
Event('user_registered', 'Пользователь\nзарегистрирован')
Event('user_logged_in', 'Пользователь\nвошёл в систему')
Event('access_restored', 'Доступ\nвосстановлен')

' ЭТАП 2. Профилирование
Event('questionnaire_filled', 'Анкета\nзаполнена')
Event('profile_updated', 'Профиль\nобновлён')
Event('constraints_selected', 'Ограничения\nвыбраны')

' ЭТАП 3. Генерация
Event('plan_requested', 'План\nзапрошен')
Event('safety_filter_applied', 'Фильтр\nбезопасности применён')
Event('unsafe_excluded', 'Противопоказанные\nисключены')
Event('exercises_ranked', 'Упражнения\nранжированы')
Event('plan_assembled', 'План\nскомпонован')
Event('plan_generated', 'План\nсгенерирован')

' ЭТАП 4. Выполнение и обратная связь
Event('plan_viewed', 'План\nпросмотрен')
Event('workout_started', 'Тренировка\nначата')
Event('exercise_rated', 'Упражнение\nоценено')
Event('exercise_skipped', 'Упражнение\nзаменено')
Event('workout_finished', 'Тренировка\nзавершена')

' ЭТАП 5. История
Event('history_updated', 'История\nобновлена')
Event('statistics_viewed', 'Статистика\nпросмотрена')

' ЭТАП 6. Администрирование
Event('injury_created', 'Ограничение\nсоздано')
Event('injury_updated', 'Ограничение\nизменено')
Event('difficulty_word_created', 'Слово-\nмодификатор создано')
Event('model_weights_updated', 'Веса модели\nобновлены')
Event('settings_activated', 'Профиль\nактивирован')

' ЭТАП 7. Монетизация
Event('subscription_purchased', 'Подписка\nоформлена')

' Hotspots (противоречия и риски)
Comment('h1', 'H1: генерация только онлайн, офлайн — лишь чтение')
Comment('h2', 'H2: нет истории оценок, холодный старт')
Comment('h3', 'H3: риск неверно заданных весов модели')
Comment('h4', 'H4: push-уведомления без явного согласия')

user --> user_registered
newbie --> questionnaire_filled
admin --> injury_created
admin --> model_weights_updated
payment --> subscription_purchased
tracker --> workout_finished
push --> workout_started
@enduml
```

### 1.2. Mermaid

```mermaid
flowchart LR
  classDef ev fill:#ffcb81,stroke:#b06d00,color:#000
  classDef hot fill:#ff9ff3,stroke:#b30059,color:#000
  classDef act fill:#fdf3c6,stroke:#b0a000,color:#000
  classDef ext fill:#f8c8d0,stroke:#a00040,color:#000

  U(["Пользователь"]):::act
  A(["Администратор/методист"]):::act
  TRK(["Фитнес-трекер"]):::ext
  PAY(["Платёжный провайдер"]):::ext
  PSH(["Push-сервис"]):::ext

  subgraph P1["1. Аккаунт"]
    E1["Пользователь зарегистрирован"]:::ev
    E2["Пользователь вошёл в систему"]:::ev
    E3["Доступ восстановлен"]:::ev
  end
  subgraph P2["2. Профилирование"]
    E4["Анкета заполнена"]:::ev
    E5["Профиль обновлён"]:::ev
    E6["Ограничения выбраны"]:::ev
  end
  subgraph P3["3. Генерация"]
    E7["План запрошен"]:::ev
    E8["Фильтр безопасности применён"]:::ev
    E9["Противопоказанные исключены"]:::ev
    E10["Упражнения ранжированы"]:::ev
    E11["План скомпонован"]:::ev
    E12["План сгенерирован"]:::ev
  end
  subgraph P4["4. Выполнение и обратная связь"]
    E13["План просмотрен"]:::ev
    E14["Тренировка начата"]:::ev
    E15["Упражнение оценено"]:::ev
    E16["Упражнение заменено"]:::ev
    E17["Тренировка завершена"]:::ev
  end
  subgraph P5["5. История"]
    E18["История обновлена"]:::ev
    E19["Статистика просмотрена"]:::ev
  end
  subgraph P6["6. Администрирование"]
    E20["Ограничение создано"]:::ev
    E21["Ограничение изменено"]:::ev
    E22["Слово-модификатор создано"]:::ev
    E23["Веса модели обновлены"]:::ev
    E24["Профиль настроек активирован"]:::ev
  end
  subgraph P7["7. Монетизация"]
    E25["Подписка оформлена"]:::ev
  end

  H1["H1: генерация только онлайн"]:::hot
  H2["H2: холодный старт"]:::hot
  H3["H3: риск неверных весов"]:::hot
  H4["H4: push без согласия"]:::hot

  E1 --> E2 --> E4 --> E7 --> E8 --> E9 --> E10 --> E11 --> E12 --> E13 --> E14 --> E15 --> E17 --> E18
  E15 --> E16
  E14 --> H4
  E7 --> H1
  E10 --> H2
  E23 --> H3
  E18 --> E19
  E20 --> E21
  E22 --> E23 --> E24
  E25 -.-> E24

  U -.-> E1
  A -.-> E20
  TRK -.-> E17
  PAY -.-> E25
  PSH -.-> E14
```

### 1.3. Ключевые события (реестр)

| № | Событие | Этап | Источник (команда) |
| - | ------- | ---- | ------------------ |
| 1 | Пользователь зарегистрирован | Аккаунт | RegisterUser |
| 2 | Пользователь вошёл в систему | Аккаунт | Login |
| 3 | Анкета заполнена | Профилирование | FillQuestionnaire |
| 4 | План запрошен | Генерация | GenerateWorkout |
| 5 | Фильтр безопасности применён | Генерация | ApplySafetyFilter |
| 6 | Противопоказанные исключены | Генерация | ApplySafetyFilter |
| 7 | Упражнения ранжированы | Генерация | RankExercises |
| 8 | План скомпонован | Генерация | AssemblePlan |
| 9 | План сгенерирован | Генерация | GenerateWorkout |
| 10 | Тренировка начата | Выполнение | StartWorkout |
| 11 | Упражнение оценено | Обратная связь | RateExercise |
| 12 | Упражнение заменено | Обратная связь | SkipExercise |
| 13 | История обновлена | История | FinishWorkout |
| 14 | Ограничение создано | Администрирование | CreateInjury |
| 15 | Веса модели обновлены | Администрирование | UpdateModelWeights |
| 16 | Профиль настроек активирован | Администрирование | ActivateSettingsProfile |

---

## 2. Уровень 2. Process Modeling (моделирование процесса)

Детализирует ключевые потоки в виде цепочек «Команда → Агрегат → Событие → Правило → Модель представления».

### 2.1. PlantUML

```plantuml
@startuml
!include https://raw.githubusercontent.com/tmorin/plantuml-libs/master/distribution/eventstorming/single.puml

title EventStorming — Process Modeling «Генерация плана»

Person('user', 'Пользователь')
UserInterface('ui_anketa', 'Экран\nанкеты')
Command('cmd_fill', 'Заполнить\nанкету')
Aggregate('agg_profile', 'Профиль\nпользователя')
DomainEvent('ev_filled', 'Анкета\nзаполнена')
Command('cmd_gen', 'Сгенерировать\nплан')
Aggregate('agg_plan', 'План\nтренировки')
DomainEvent('ev_requested', 'План\nзапрошен')
Policy('pol_safety', 'Правило\nбезопасности')
Command('cmd_filter', 'Применить фильтр\nбезопасности')
DomainEvent('ev_excluded', 'Противопоказанные\nисключены')
Policy('pol_rank', 'Правило\nранжирования')
Command('cmd_rank', 'Ранжировать\n(k-NN)')
DomainEvent('ev_ranked', 'Упражнения\nранжированы')
Command('cmd_assemble', 'Скомпоновать\nпо слотам')
DomainEvent('ev_assembled', 'План\nскомпонован')
ReadModel('rm_plan', 'Модель плана\n(слоты, объяснение)')
UserInterface('ui_plan', 'Экран\nплана')

user --> ui_anketa
ui_anketa --> cmd_fill
cmd_fill --> agg_profile
agg_profile --> ev_filled
ev_filled --> cmd_gen
cmd_gen --> agg_plan
agg_plan --> ev_requested
ev_requested --> pol_safety
pol_safety --> cmd_filter
cmd_filter --> ev_excluded
ev_excluded --> pol_rank
pol_rank --> cmd_rank
cmd_rank --> ev_ranked
ev_ranked --> cmd_assemble
cmd_assemble --> ev_assembled
ev_assembled --> rm_plan
rm_plan --> ui_plan
@enduml
```

### 2.2. PlantUML — поток обратной связи и администрирования

```plantuml
@startuml
!include https://raw.githubusercontent.com/tmorin/plantuml-libs/master/distribution/eventstorming/single.puml

title EventStorming — Process Modeling «Обратная связь и конфигурация»

Person('user', 'Пользователь')
Person('admin', 'Администратор')
UserInterface('ui_exec', 'Экран\nвыполнения')
Command('cmd_rate', 'Оценить\nупражнение')
Aggregate('agg_item', 'Элемент\nплана')
DomainEvent('ev_rated', 'Упражнение\nоценено')
DomainEvent('ev_skipped', 'Упражнение\nзаменено')
ReadModel('rm_fb', 'Модель\nобратной связи')
Policy('pol_learn', 'Правило\nобучения')

Command('cmd_injury', 'Создать\nограничение')
Aggregate('agg_dict', 'Справочник\nограничений')
DomainEvent('ev_injury', 'Ограничение\nсоздано')
ReadModel('rm_inj', 'Список\nограничений')
Policy('pol_apply', 'Правило\nприменения')

user --> ui_exec
ui_exec --> cmd_rate
cmd_rate --> agg_item
agg_item --> ev_rated
cmd_rate --> ev_skipped
ev_rated --> rm_fb
rm_fb --> pol_learn
ev_skipped --> rm_fb

admin --> cmd_injury
cmd_injury --> agg_dict
agg_dict --> ev_injury
ev_injury --> rm_inj
ev_injury --> pol_apply
pol_apply --> pol_learn : влияет на\nследующую генерацию
@enduml
```

### 2.3. Mermaid

```mermaid
flowchart LR
  classDef cmd fill:#aec6cf,stroke:#3b5b73,color:#000
  classDef pol fill:#d9c2f0,stroke:#6a3d9a,color:#000
  classDef ev fill:#ffcb81,stroke:#b06d00,color:#000
  classDef agg fill:#fdf3a0,stroke:#b0a000,color:#000
  classDef rm fill:#b7e1b5,stroke:#2e7d32,color:#000
  classDef ui fill:#b7e1b5,stroke:#2e7d32,color:#000
  classDef act fill:#fff2b0,stroke:#b0a000,color:#000

  U(["Пользователь"]):::act
  A(["Администратор"]):::act

  subgraph GEN["Поток генерации плана"]
    UI1["Экран анкеты"]:::ui
    C1["Заполнить анкету"]:::cmd
    AG1["Профиль пользователя"]:::agg
    E1["Анкета заполнена"]:::ev
    C2["Сгенерировать план"]:::cmd
    AG2["План тренировки"]:::agg
    E2["План запрошен"]:::ev
    P1["Правило безопасности"]:::pol
    C3["Применить фильтр"]:::cmd
    E3["Противопоказанные исключены"]:::ev
    P2["Правило ранжирования"]:::pol
    C4["Ранжировать k-NN"]:::cmd
    E4["Упражнения ранжированы"]:::ev
    C5["Скомпоновать по слотам"]:::cmd
    E5["План скомпонован"]:::ev
    RM1["Модель плана"]:::rm
    UI2["Экран плана"]:::ui
  end

  subgraph FB["Поток обратной связи"]
    UI3["Экран выполнения"]:::ui
    C6["Оценить упражнение"]:::cmd
    AG3["Элемент плана"]:::agg
    E6["Упражнение оценено"]:::ev
    E7["Упражнение заменено"]:::ev
    RM2["Модель обратной связи"]:::rm
    P3["Правило обучения"]:::pol
  end

  subgraph CONF["Поток конфигурации"]
    C7["Создать ограничение"]:::cmd
    AG4["Справочник ограничений"]:::agg
    E8["Ограничение создано"]:::ev
    RM3["Список ограничений"]:::rm
    P4["Правило применения"]:::pol
  end

  U --> UI1 --> C1 --> AG1 --> E1 --> C2 --> AG2 --> E2 --> P1 --> C3 --> E3 --> P2 --> C4 --> E4 --> C5 --> E5 --> RM1 --> UI2
  U --> UI3 --> C6 --> AG3 --> E6 --> RM2 --> P3
  C6 --> E7 --> RM2
  A --> C7 --> AG4 --> E8 --> RM3
  E8 --> P4 --> P3
```

---

## 3. Уровень 3. Software Design (проектирование ПО)

Группировка агрегатов по ограниченным контекстам (bounded contexts) и определение владения данными.

### 3.1. PlantUML

```plantuml
@startuml
!include https://raw.githubusercontent.com/tmorin/plantuml-libs/master/distribution/eventstorming/single.puml

title EventStorming — Software Design «Ограниченные контексты и агрегаты»

package "Identity & Access" {
  Aggregate('agg_user', 'User\n(аккаунт, роль)')
}
package "Profiling" {
  Aggregate('agg_profile', 'UserProfile\n(уровень, инвентарь,\nограничения)')
}
package "Recommendation & Safety" {
  Aggregate('agg_catalog', 'ExerciseCatalog')
  Aggregate('agg_engine', 'RecommendationEngine\n(веса, фильтр)')
}
package "Training Journal" {
  Aggregate('agg_plan', 'WorkoutPlan')
  Aggregate('agg_item', 'WorkoutItem')
  Aggregate('agg_feedback', 'Feedback')
}
package "Configuration" {
  Aggregate('agg_injury', 'InjuryDictionary')
  Aggregate('agg_words', 'DifficultyWordDictionary')
  Aggregate('agg_settings', 'ModelSettings')
}
package "Monetization" {
  Aggregate('agg_sub', 'Subscription')
}

agg_user ..> agg_profile : предоставляет\nидентичность
agg_profile ..> agg_engine : вход генерации
agg_catalog ..> agg_engine : данные упражнений
agg_engine ..> agg_plan : создаёт план
agg_plan ..> agg_item : содержит слоты
agg_item ..> agg_feedback : порождает оценку
agg_feedback ..> agg_engine : обратная связь
agg_injury ..> agg_engine : флаги ограничений
agg_words ..> agg_catalog : корректирует сложность
agg_settings ..> agg_engine : веса модели
agg_sub ..> agg_user : привязка подписки
@enduml
```

### 3.2. Mermaid

```mermaid
flowchart TB
  classDef agg fill:#fdf3a0,stroke:#b0a000,color:#000
  classDef ctx fill:#ffffff,stroke:#666666,color:#000

  subgraph CTX1["Identity & Access"]
    A1["User (аккаунт, роль)"]:::agg
  end
  subgraph CTX2["Profiling"]
    A2["UserProfile (уровень, инвентарь, ограничения)"]:::agg
  end
  subgraph CTX3["Recommendation & Safety"]
    A3["ExerciseCatalog"]:::agg
    A4["RecommendationEngine (веса, фильтр)"]:::agg
  end
  subgraph CTX4["Training Journal"]
    A5["WorkoutPlan"]:::agg
    A6["WorkoutItem"]:::agg
    A7["Feedback"]:::agg
  end
  subgraph CTX5["Configuration"]
    A8["InjuryDictionary"]:::agg
    A9["DifficultyWordDictionary"]:::agg
    A10["ModelSettings"]:::agg
  end
  subgraph CTX6["Monetization"]
    A11["Subscription"]:::agg
  end

  A1 -->|идентичность| A2
  A2 -->|вход генерации| A4
  A3 -->|данные упражнений| A4
  A4 -->|создаёт| A5
  A5 -->|содержит| A6
  A6 -->|порождает| A7
  A7 -->|обратная связь| A4
  A8 -->|флаги| A4
  A9 -->|сложность| A3
  A10 -->|веса| A4
  A11 -->|подписка| A1
```

### 3.3. Описание контекстов

| Ограниченный контекст | Агрегаты | Владеет данными | Связанные события |
| --------------------- | -------- | --------------- | ----------------- |
| **Identity & Access** | User | `users`, JWT | Пользователь зарегистрирован/вошёл |
| **Profiling** | UserProfile | `user_equipment`, `user_injuries` | Анкета заполнена, ограничения выбраны |
| **Recommendation & Safety** | ExerciseCatalog, RecommendationEngine | `exercises`, `system_settings` | Фильтр применён, упражнения ранжированы |
| **Training Journal** | WorkoutPlan, WorkoutItem, Feedback | `workout_history`, `workout_items`, `feedback`, `saved_plans` | План сгенерирован, упражнение оценено |
| **Configuration** | InjuryDictionary, DifficultyWordDictionary, ModelSettings | `injuries`, `difficulty_level_words`, `system_settings` | Ограничение создано, веса обновлены |
| **Monetization** | Subscription | подписки пользователей | Подписка оформлена |

**Hotspots, перенесённые в проектирование:**

- **H1 (офлайн):** генерация остаётся серверной операцией; мобильный клиент кэширует результат → влияет на контекст Training Journal (ReadModel).
- **H2 (холодный старт):** контентная фильтрация не требует истории → контекст Recommendation & Safety.
- **H3 (веса модели):** требуется версионирование профилей и валидация → контекст Configuration.
- **H4 (push):** согласие пользователя обязательно → Identity & Access / Profiling.

---

**Связанные файлы:** [[Лабораторная-3]] · [[Event Modeling]] · [[C4 Model]] · [[Схема базы данных]]
