#!/usr/bin/env python3
"""Расчёт моделей GOMS (web) и TLM (mobile) для отчёта ЛР6.

Запуск:
    python lr6/scripts/goms_tlm.py
    python lr6/scripts/goms_tlm.py --write

Константы операторов взяты из методички ЛР6 (GOMS): K=0.2, P=1.1, H=0.4, M=1.35.
Для TLM приняты учебные константы (Bjerre & Pedersen, Touch Level Model),
явно зафиксированные в отчёте: T=0.2, D=0.4, F=0.1, M=1.35, R=0.5.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

GOMS_OPERATORS = {"K": 0.2, "P": 1.1, "H": 0.4, "M": 1.35}
TLM_OPERATORS = {"T": 0.2, "D": 0.4, "F": 0.1, "M": 1.35, "R": 0.5}

GOMS_MODELS = [
    {
        "form": "1. Вход (e-mail 12 симв., пароль 10 симв.)",
        "variant": "A. Базовая: нет autofocus, Enter не отправляет, кнопка «Войти» мышью",
        "method": "Только мышь (навигация между полями мышью)",
        "sequence": "H P K H M 12K H P K H M 10K H P K",
        "comment": "Клик по e-mail → ввод → клик по паролю → ввод → клик по кнопке",
    },
    {
        "form": "1. Вход (e-mail 12 симв., пароль 10 симв.)",
        "variant": "A. Базовая: нет autofocus, Enter не отправляет, кнопка «Войти» мышью",
        "method": "Клавиатура + мышь (Tab между полями)",
        "sequence": "H P K H M 12K K(Tab) M 10K H P K",
        "comment": "Клик по e-mail → ввод → Tab → ввод пароля → клик по кнопке",
    },
    {
        "form": "1. Вход (e-mail 12 симв., пароль 10 симв.)",
        "variant": "B. Оптимизированная: autofocus e-mail, Tab, Enter отправляет",
        "method": "Только мышь (клик по паролю, Enter с клавиатуры)",
        "sequence": "M 12K H P K H M 10K K(Enter)",
        "comment": "Фокус уже в e-mail → ввод → клик по паролю → ввод → Enter",
    },
    {
        "form": "1. Вход (e-mail 12 симв., пароль 10 симв.)",
        "variant": "B. Оптимизированная: autofocus e-mail, Tab, Enter отправляет",
        "method": "Клавиатура + мышь (Tab и Enter)",
        "sequence": "M 12K K(Tab) M 10K K(Enter)",
        "comment": "Руки на клавиатуре: ввод → Tab → ввод → Enter",
    },
    {
        "form": "2. Регистрация (имя 4, e-mail 12, пароль 10 симв.)",
        "variant": "A. Базовая: нет autofocus, Enter не отправляет, кнопка мышью",
        "method": "Только мышь",
        "sequence": "H P K H M 4K H P K H M 12K H P K H M 10K H P K",
        "comment": "Три клика по полям и клик по кнопке",
    },
    {
        "form": "2. Регистрация (имя 4, e-mail 12, пароль 10 симв.)",
        "variant": "A. Базовая: нет autofocus, Enter не отправляет, кнопка мышью",
        "method": "Клавиатура + мышь (Tab между полями)",
        "sequence": "H P K H M 4K K(Tab) M 12K K(Tab) M 10K H P K",
        "comment": "Клик по имени → ввод → Tab → e-mail → Tab → пароль → клик по кнопке",
    },
    {
        "form": "2. Регистрация (имя 4, e-mail 12, пароль 10 симв.)",
        "variant": "B. Оптимизированная: autofocus имени, Tab, Enter отправляет",
        "method": "Только мышь (клики по полям, Enter)",
        "sequence": "M 4K H P K H M 12K H P K H M 10K K(Enter)",
        "comment": "Фокус в имени → ввод → клик e-mail → ввод → клик пароль → ввод → Enter",
    },
    {
        "form": "2. Регистрация (имя 4, e-mail 12, пароль 10 симв.)",
        "variant": "B. Оптимизированная: autofocus имени, Tab, Enter отправляет",
        "method": "Клавиатура + мышь (Tab и Enter)",
        "sequence": "M 4K K(Tab) M 12K K(Tab) M 10K K(Enter)",
        "comment": "Руки на клавиатуре: ввод → Tab → ввод → Tab → ввод → Enter",
    },
    {
        "form": "3. Оценка упражнения (оценка 1–10, сложность, «Сохранить»)",
        "variant": "A. Базовая: два выпадающих списка + кнопка",
        "method": "Только мышь",
        "sequence": "H M P K P K P K P K P K P K",
        "comment": "Открыть оценку → выбрать → открыть сложность → выбрать → сохранить",
    },
    {
        "form": "3. Оценка упражнения (оценка 1–10, сложность, «Сохранить»)",
        "variant": "A. Базовая: два выпадающих списка + кнопка",
        "method": "Клавиатура + мышь (клик, стрелки, Tab)",
        "sequence": "H P K H M K(Down) K(Enter) K(Tab) M K(Down) K(Enter) K(Enter)",
        "comment": "Клик по первому списку → выбор с клавиатуры → Tab → второй список → Enter",
    },
    {
        "form": "3. Оценка упражнения (оценка 1–10, сложность, «Сохранить»)",
        "variant": "B. Оптимизированная: сегментированные чипы оценки и сложности",
        "method": "Только мышь",
        "sequence": "H M P K P K P K",
        "comment": "Три прямых клика: оценка, сложность, сохранить",
    },
    {
        "form": "3. Оценка упражнения (оценка 1–10, сложность, «Сохранить»)",
        "variant": "B. Оптимизированная: сегментированные чипы оценки и сложности",
        "method": "Клавиатура + мышь (Tab, стрелки, Enter)",
        "sequence": "H M K(Tab) K(Down) K(Down) K(Tab) K(Down) K(Tab) K(Enter)",
        "comment": "Фокус на группе чипов → стрелки → Tab → выбор сложности → Tab → Enter",
    },
]

TLM_MODELS = [
    {
        "form": "M1. Вход в мобильное приложение (e-mail 12, пароль 10 симв.)",
        "sequence": "M T 12T T 10T T R",
        "comment": "Тап по полю e-mail → ввод 12 симв. → тап по паролю → ввод 10 симв. → тап «Войти» → отклик",
    },
    {
        "form": "M2. Быстрый старт генерации (2 чипа мышц, ползунок, 1 чип инвентаря, «Сгенерировать»)",
        "sequence": "M T T D T F T R",
        "comment": "Тапы чипов, перетаскивание ползунка длительности, flick к кнопке, тап, отклик",
    },
    {
        "form": "M3. Оценка и завершение упражнения (чип оценки + «Упражнение выполнено»)",
        "sequence": "M T T R",
        "comment": "Тап оценки → тап «Выполнено» → отклик сервера/переход к следующему слоту",
    },
    {
        "form": "M4. Таймер отдыха (запуск/пауза)",
        "sequence": "M T",
        "comment": "Тап по блоку таймера",
    },
]


def parse_sequence(sequence: str) -> tuple[dict[str, int], float]:
    counts: dict[str, int] = {}
    total = 0.0
    for raw in sequence.split():
        match = re.fullmatch(r"(\d+)?([A-Za-z]+)(?:\([^)]*\))?", raw)
        if not match:
            raise ValueError(f"Некорректный оператор: {raw!r}")
        repeat = int(match.group(1) or 1)
        op = match.group(2).upper()
        table = GOMS_OPERATORS if op in GOMS_OPERATORS else TLM_OPERATORS
        if op not in table:
            raise ValueError(f"Неизвестный оператор {op!r} в {raw!r}")
        counts[op] = counts.get(op, 0) + repeat
        total += repeat * table[op]
    return counts, round(total, 2)


def build_markdown() -> str:
    lines: list[str] = []
    lines.append("# Модели GOMS для веб-приложения (12 моделей)")
    lines.append("")
    lines.append("> Файл сформирован скриптом `lr6/scripts/goms_tlm.py`. Это **модельные расчёты**, а не результаты опроса пользователей.")
    lines.append("")
    lines.append("## Допущения")
    lines.append("")
    lines.append("- Операторы по методичке ЛР6: `K = 0.2 с` (нажатие клавиши/клик), `P = 1.1 с` (указание), `H = 0.4 с` (перемещение руки), `M = 1.35 с` (ментальная пауза).")
    lines.append("- `K(Tab)`, `K(Enter)`, `K(Down)` — нажатия клавиш с временем `K`.")
    lines.append("- `12K` означает 12 последовательных нажатий клавиш (когнитивная единица ввода, один `M` перед ней).")
    lines.append("- Кнопка мыши учитывается как `K` (нажатие), наведение — `P`, перенос руки — `H`.")
    lines.append("- Формы: (1) вход, (2) регистрация, (3) форма оценки упражнения. Варианты: A — базовая, B — оптимизированная; методы: только мышь и клавиатура+мышь.")
    lines.append("")
    lines.append("## Сводная таблица 12 моделей")
    lines.append("")
    lines.append("| № | Форма | Вариант | Метод ввода | Последовательность операторов | Состав | Время, с | Комментарий |")
    lines.append("| - | ----- | ------- | ----------- | ----------------------------- | ------ | -------- | ----------- |")
    for idx, model in enumerate(GOMS_MODELS, 1):
        counts, total = parse_sequence(model["sequence"])
        composition = ", ".join(f"{op}={counts[op]}" for op in ["K", "P", "H", "M"] if op in counts)
        lines.append(
            f"| {idx} | {model['form']} | {model['variant']} | {model['method']} | "
            f"`{model['sequence']}` | {composition} | **{total:.2f}** | {model['comment']} |"
        )
    lines.append("")
    lines.append("## Сравнение вариантов A/B")
    lines.append("")
    lines.append("| Форма | Метод ввода | A, с | B, с | Выигрыш B, с | Выигрыш B, % |")
    lines.append("| ----- | ----------- | ---- | ---- | ------------- | ------------- |")
    for i in range(0, len(GOMS_MODELS), 4):
        block = GOMS_MODELS[i : i + 4]
        if len(block) < 4:
            continue
        form = block[0]["form"]
        for offset_a, offset_b in ((0, 2), (1, 3)):
            a = block[offset_a]
            b = block[offset_b]
            _, ta = parse_sequence(a["sequence"])
            _, tb = parse_sequence(b["sequence"])
            gain = ta - tb
            pct = gain / ta * 100 if ta else 0
            lines.append(
                f"| {form} | {a['method']} | {ta:.2f} | {tb:.2f} | {gain:.2f} | {pct:.1f}% |"
            )
    lines.append("")
    lines.append("## Вывод")
    lines.append("")
    lines.append("- Во всех трёх формах вариант B (autofocus, Tab/Enter, сегментированные чипы) даёт меньшее расчётное время, чем вариант A, при обоих методах ввода.")
    lines.append("- Наибольший выигрыш даёт отказ от выпадающих списков в форме оценки и отправка формы с клавиатуры.")
    lines.append("- Модель GOMS не учитывает ошибки пользователя; результаты используются для сравнения вариантов, а не как абсолютная оценка времени.")
    lines.append("")
    lines.append("## Модели TLM/KLM для мобильного приложения (4 формы)")
    lines.append("")
    lines.append("> Файл сформирован скриптом `lr6/scripts/goms_tlm.py`. Учебные константы TLM: `T = 0.2 с` (тап), `D = 0.4 с` (перетаскивание), `F = 0.1 с` (flick), `M = 1.35 с`, `R = 0.5 с` (отклик системы).")
    lines.append("")
    lines.append("| № | Форма (мобильная) | Последовательность | Состав | Время, с | Комментарий |")
    lines.append("| - | ----------------- | ------------------ | ------ | -------- | ----------- |")
    for idx, model in enumerate(TLM_MODELS, 1):
        counts, total = parse_sequence(model["sequence"])
        composition = ", ".join(f"{op}={counts[op]}" for op in ["T", "D", "F", "M", "R"] if op in counts)
        lines.append(
            f"| {idx} | {model['form']} | `{model['sequence']}` | {composition} | **{total:.2f}** | {model['comment']} |"
        )
    lines.append("")
    lines.append("## Вывод по TLM")
    lines.append("")
    lines.append("- Быстрый старт генерации (M2) и оценка упражнения (M3) укладываются в несколько секунд; основной вклад вносит ментальная пауза `M`, а не жесты.")
    lines.append("- Для экрана входа время определяется вводом текста (22 тапа) — рекомендуется автозаполнение/биометрия в будущих версиях.")
    lines.append("")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Расчёт GOMS/TLM для ЛР6")
    parser.add_argument("--write", action="store_true", help="Записать markdown в lr6/goms и lr6/tlm")
    args = parser.parse_args()

    markdown = build_markdown()
    if args.write:
        root = Path(__file__).resolve().parents[1]
        (root / "goms").mkdir(parents=True, exist_ok=True)
        (root / "tlm").mkdir(parents=True, exist_ok=True)
        goms_text, tlm_text = markdown.split("## Модели TLM/KLM для мобильного приложения (4 формы)")
        (root / "goms" / "goms-models.md").write_text(goms_text.rstrip() + "\n", encoding="utf-8")
        (root / "tlm" / "tlm-models.md").write_text(
            "# Модели TLM/KLM для мобильного приложения (4 формы)\n\n"
            + "## Модели TLM/KLM для мобильного приложения (4 формы)"
            + tlm_text,
            encoding="utf-8",
        )
        print("Записаны lr6/goms/goms-models.md и lr6/tlm/tlm-models.md")
    else:
        print(markdown)


if __name__ == "__main__":
    main()
