# Данные ЛР6

> **Внимание.** Файлы `preliminary_synthetic_*` — **предварительные синтетические (модельные) данные**, созданные для проверки пайплайна расчётов. Это **НЕ результаты реального опроса пользователей**. Перед защитой их нужно заменить реальными данными.

## Шаблоны для реального опроса (только заголовки)

| Шаблон | Колонки |
| ------ | ------- |
| `sus_responses_template.csv` | `participant_id, platform, q1…q10, sus_score, data_status, notes` |
| `tasks_template.csv` | `participant_id, platform, task_id, success, time_sec, errors, notes, data_status` |
| `cardsort_template.csv` | `participant_id, platform, card_id, expected_category, chosen_category, first_click_ok, data_status, notes` |
| `treejack_template.csv` | `participant_id, platform, task_id, completed, direct_success, time_sec, data_status, notes` |
| `expectations_template.csv` | `participant_id, platform, element_id, expected_behavior, matches_planned, data_status, notes` |
| `checklist_template.csv` | `checklist_id, item_id, platform, critical, result, comment, data_status` |

## Предварительные синтетические данные (НЕ РЕАЛЬНЫЙ ОПРОС)

| Файл | Содержимое | Пометка |
| ---- | ---------- | ------- |
| `preliminary_synthetic_sus.csv` | 5 синтетических участников × 2 платформы, ответы SUS | `data_status=preliminary_synthetic_NOT_REAL_SURVEY` |
| `preliminary_synthetic_tasks.csv` | 5 × 6 заданий × 2 платформы | то же |
| `preliminary_synthetic_cardsort.csv` | 5 × 8 карточек × 2 платформы | то же |
| `preliminary_synthetic_treejack.csv` | 5 × 4 задания × 2 платформы | то же |
| `preliminary_synthetic_expectations.csv` | 5 × 6 элементов × 2 платформы | то же |
| `calculated_summary.md` | Сводка, автоматически рассчитанная `lr6/scripts/recalc.py` | заголовки содержат «ПРЕДВАРИТЕЛЬНЫЕ СИНТЕТИЧЕСКИЕ ДАННЫЕ (НЕ РЕАЛЬНЫЙ ОПРОС)» |

## Как заменить на реальные данные

1. Собрать реальные протоколы (см. `lr6/protocols/`), обезличить участников (`P01`…).
2. Заполнить CSV по шаблонам и сохранить как `real_sus.csv`, `real_tasks.csv`, `real_cardsort.csv`, `real_treejack.csv`, `real_expectations.csv`; в `data_status` указать `real_or_coded`.
3. Пересчитать:

```powershell
# из корня AI-Coach.wiki
python lr6/scripts/recalc.py --data-dir lr6/data --prefix real_ --out lr6/data/calculated_summary.md
```

4. Обновить `lr6/report-draft.md`: убрать пометку «черновик», заменить таблицы реальными значениями, пересчитать выводы.
5. Удалить/архивировать синтетические CSV либо оставить в папке `synthetic_demo/` с явной пометкой, чтобы не смешивать с реальными.
