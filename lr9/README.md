# ЛР9 — оглавление материалов

| Файл | Назначение |
| ---- | ---------- |
| [`test-plan.md`](test-plan.md) | Тест-план: объект, уровни и пирамида, автоматизируемое/нет, риски, окружение и данные, критерии входа/выхода, стратегия прогона |
| [`test-cases.md`](test-cases.md) | 53 функциональных/нефункциональных тест-кейса + 4 регрессионных (ЭК, ГЗ, СМ, ПТ) с фактическими автотестами |
| [`traceability-matrix.md`](traceability-matrix.md) | Матрица «US / требование → тест-кейс → конкретный автотест»; 23 API- и 83 UI-теста |
| [`test-report.md`](test-report.md) | Отчёт по тестированию: метрики, прогоны, покрытие, CI, flaky, готовность к релизу, передача для финального отчёта |
| [`report-lr9.pdf`](report-lr9.pdf) | PDF-отчёт ЛР9 (пирамида, обоснование Playwright, POM/данные, метрики, дефекты, CI, flaky, готовность, промпт-инжиниринг) |
| [`report-lr9.html`](report-lr9.html) | HTML-исходник PDF-отчёта (рендер: `AI-Coach-web/e2e/scripts/render-report.mjs`) |
| [`defects/BUG-01.md`](defects/BUG-01.md) | Дефект: статус «Оценка -1 / 10» после замены упражнения |
| [`defects/BUG-02.md`](defects/BUG-02.md) | Дефект: контраст подсказки на `/generator` (WCAG 1.4.3) |
| [`defects/BUG-03.md`](defects/BUG-03.md) | Дефект: accessible name кнопок не содержит видимый текст (`/admin`, `/assistant`) |
| [`defects/BUG-04.md`](defects/BUG-04.md) | Дефект: Escape в XAI-модалке не возвращает фокус |

**Тестовый проект:** `AI-Coach-web/e2e/` — [`README.md`](../../AI-Coach-web/e2e/README.md) (стек, установка, команды, POM, env, CI).
**Карточки дефектов в web-репозитории:** `AI-Coach-web/docs/defects/BUG-01.md`…`BUG-04.md`.

## Ключевые результаты

- **190 исполнений** в полном локальном прогоне (23 API + 166 UI + 1 setup), 0 failed / 0 skipped / 0 flaky (retries=0): 83 логических UI-теста в Chromium и Firefox (1440×900 и 375×812) + 23 API-теста.
- **Unit-покрытие:** web — 86 тестов, 98,94 % строк; backend — 169 тестов, 97,24 % (по отчёту backend CI).
- **Визуальная регрессия:** 6 тестов (12 сравнений, desktop + mobile); **axe:** 0 critical/serious на 9 экранах/вкладках после исправлений; **k6:** 7446 запросов, 0 % ошибок, p95 12,46 мс.
- **4 дефекта** (BUG-01…BUG-04) с циклом red → green: красный CI-прогон [51410206771](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51410206771) → исправления в web → зелёные прогоны [51412215504](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51412215504) и [51413682271](https://github.com/fpmi-hci-2026/AI-Coach-web/actions/runs/51413682271) (visual + Linux-эталоны).
- **Ручные чек-листы ЛР6:** [`lr6/data/real_checklists.csv`](../lr6/data/real_checklists.csv) актуальны без изменений для ручной экспертной проверки (эстетика, тональность, экспертная корректность); автоматизируемая часть перекрыта UI- и axe-тестами; отдельный ручной прогон в рамках ЛР9 не проводился.
- **Ограничения:** подтверждение сброса пароля валидным токеном не автоматизировано через UI (нет доставки писем); rate limit 429 в UI проверяется через `page.route`; SonarQube не настраивался, quality gate не подтверждён.
