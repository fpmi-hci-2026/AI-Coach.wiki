#!/usr/bin/env python3
"""Пересчёт метрик ЛР6 из CSV (SUS, task success, time-on-task, card sort, TreeJack, ожидания).

Запуск:
    python lr6/scripts/recalc.py
    python lr6/scripts/recalc.py --data-dir lr6/data --prefix preliminary_synthetic_
    python lr6/scripts/recalc.py --out lr6/data/calculated_summary.md

Скрипт не зависит от внешних библиотек. Все входные CSV должны содержать колонку
data_status; строки с status, не содержащим "preliminary_synthetic", считаются
реальными данными и не смешиваются с предварительными (скрипт выводит их отдельно).
"""
from __future__ import annotations

import argparse
import csv
import math
import statistics
import sys
from pathlib import Path
from typing import Any

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

Z_95 = 1.96
PRELIMINARY_MARK = "preliminary_synthetic"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def to_float(value: str) -> float:
    return float(value.strip().replace(",", "."))


def mean(values: list[float]) -> float | None:
    return round(statistics.mean(values), 2) if values else None


def median(values: list[float]) -> float | None:
    return round(statistics.median(values), 2) if values else None


def wald_ci(successes: int, total: int) -> tuple[float, float] | None:
    """Доверительный интервал Уолда для доли успехов (95%)."""
    if total <= 0:
        return None
    p = successes / total
    delta = Z_95 * math.sqrt(max(p * (1 - p), 0.0) / total)
    return (round(max(0.0, p - delta), 3), round(min(1.0, p + delta), 3))


def sus_score(row: dict[str, str]) -> float:
    """Стандартная формула SUS: нечётные (x-1), чётные (5-x), сумма * 2.5."""
    total = 0
    for i in range(1, 11):
        value = int(row[f"q{i}"])
        if value < 1 or value > 5:
            raise ValueError(f"SUS q{i} вне диапазона 1–5 у участника {row.get('participant_id')}")
        total += (value - 1) if i % 2 == 1 else (5 - value)
    return round(total * 2.5, 2)


def split_by_status(rows: list[dict[str, str]]) -> dict[str, list[dict[str, str]]]:
    groups: dict[str, list[dict[str, str]]] = {"preliminary": [], "real": []}
    for row in rows:
        status = row.get("data_status", "")
        key = "preliminary" if PRELIMINARY_MARK in status else "real"
        groups[key].append(row)
    return groups


def summarize_sus(rows: list[dict[str, str]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    platforms = sorted({row["platform"] for row in rows})
    for platform in platforms:
        subset = [row for row in rows if row["platform"] == platform]
        scores = [sus_score(row) for row in subset]
        result[platform] = {
            "n": len(scores),
            "scores": scores,
            "mean": mean(scores),
            "median": median(scores),
            "min": min(scores) if scores else None,
            "max": max(scores) if scores else None,
        }
    return result


def summarize_tasks(rows: list[dict[str, str]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    platforms = sorted({row["platform"] for row in rows})
    for platform in platforms:
        subset = [row for row in rows if row["platform"] == platform]
        successes = sum(int(row["success"]) for row in subset)
        times = [to_float(row["time_sec"]) for row in subset]
        errors = sum(int(row.get("errors") or 0) for row in subset)
        per_task: dict[str, Any] = {}
        for task_id in sorted({row["task_id"] for row in subset}):
            task_rows = [row for row in subset if row["task_id"] == task_id]
            task_times = [to_float(row["time_sec"]) for row in task_rows]
            task_success = sum(int(row["success"]) for row in task_rows)
            per_task[task_id] = {
                "n": len(task_rows),
                "success_rate": round(task_success / len(task_rows) * 100, 1) if task_rows else None,
                "mean_time": mean(task_times),
            }
        result[platform] = {
            "n": len(subset),
            "successes": successes,
            "success_rate": round(successes / len(subset) * 100, 1) if subset else None,
            "success_ci": wald_ci(successes, len(subset)),
            "mean_time": mean(times),
            "median_time": median(times),
            "errors": errors,
            "per_task": per_task,
        }
    return result


def summarize_cardsort(rows: list[dict[str, str]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    platforms = sorted({row["platform"] for row in rows})
    for platform in platforms:
        subset = [row for row in rows if row["platform"] == platform]
        correct = sum(1 for row in subset if row["chosen_category"] == row["expected_category"])
        first_click = sum(int(row["first_click_ok"]) for row in subset)
        failed_cards = sorted(
            {
                row["card_id"]
                for row in subset
                if row["chosen_category"] != row["expected_category"]
                or int(row["first_click_ok"]) == 0
            }
        )
        result[platform] = {
            "n": len(subset),
            "correct_rate": round(correct / len(subset) * 100, 1) if subset else None,
            "first_click_rate": round(first_click / len(subset) * 100, 1) if subset else None,
            "failed_cards": failed_cards,
        }
    return result


def summarize_treejack(rows: list[dict[str, str]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    platforms = sorted({row["platform"] for row in rows})
    for platform in platforms:
        subset = [row for row in rows if row["platform"] == platform]
        completed = sum(int(row["completed"]) for row in subset)
        direct = sum(int(row["direct_success"]) for row in subset)
        times = [to_float(row["time_sec"]) for row in subset]
        result[platform] = {
            "n": len(subset),
            "completion_rate": round(completed / len(subset) * 100, 1) if subset else None,
            "direct_success_rate": round(direct / len(subset) * 100, 1) if subset else None,
            "mean_time": mean(times),
        }
    return result


def summarize_expectations(rows: list[dict[str, str]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    platforms = sorted({row["platform"] for row in rows})
    for platform in platforms:
        subset = [row for row in rows if row["platform"] == platform]
        matched = sum(int(row["matches_planned"]) for row in subset)
        mismatched = sorted({row["element_id"] for row in subset if int(row["matches_planned"]) == 0})
        result[platform] = {
            "n": len(subset),
            "match_rate": round(matched / len(subset) * 100, 1) if subset else None,
            "mismatched_elements": mismatched,
        }
    return result


def build_summary(data_dir: Path, prefix: str) -> tuple[str, bool]:
    datasets = {
        "sus": data_dir / f"{prefix}sus.csv",
        "tasks": data_dir / f"{prefix}tasks.csv",
        "cardsort": data_dir / f"{prefix}cardsort.csv",
        "treejack": data_dir / f"{prefix}treejack.csv",
        "expectations": data_dir / f"{prefix}expectations.csv",
    }
    missing = [str(path.name) for path in datasets.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(f"Не найдены CSV: {', '.join(missing)}")

    lines: list[str] = []
    lines.append("# Сводка расчётов ЛР6 (сформировано `lr6/scripts/recalc.py`)")
    lines.append("")
    lines.append(f"- Каталог данных: `{data_dir.as_posix()}`")
    lines.append(f"- Префикс файлов: `{prefix}`")
    lines.append("")

    has_preliminary = False
    has_real = False
    for key, path in datasets.items():
        rows = read_csv(path)
        groups = split_by_status(rows)
        if groups["preliminary"]:
            has_preliminary = True
            lines.append(f"## {key}: ПРЕДВАРИТЕЛЬНЫЕ СИНТЕТИЧЕСКИЕ ДАННЫЕ (НЕ РЕАЛЬНЫЙ ОПРОС) — {path.name}")
            lines.append("")
            lines.extend(render_summary(key, groups["preliminary"]))
            lines.append("")
        if groups["real"]:
            has_real = True
            lines.append(f"## {key}: реальные данные — {path.name}")
            lines.append("")
            lines.extend(render_summary(key, groups["real"]))
            lines.append("")
    if not has_preliminary and not has_real:
        lines.append("_Данные не найдены._")
    return "\n".join(lines) + "\n", has_real


def render_summary(key: str, rows: list[dict[str, str]]) -> list[str]:
    lines: list[str] = []
    if key == "sus":
        summary = summarize_sus(rows)
        lines.append("| Платформа | n | SUS баллы | Среднее | Медиана | Мин | Макс |")
        lines.append("| --------- | - | --------- | ------- | ------- | --- | ---- |")
        for platform, info in summary.items():
            lines.append(
                f"| {platform} | {info['n']} | {', '.join(str(s) for s in info['scores'])} | "
                f"{info['mean']} | {info['median']} | {info['min']} | {info['max']} |"
            )
    elif key == "tasks":
        summary = summarize_tasks(rows)
        lines.append("| Платформа | Попыток | Успехов | Task success, % | 95% CI (Уолд) | Среднее время, с | Медиана, с | Ошибок |")
        lines.append("| --------- | ------- | ------- | --------------- | ------------- | ----------------- | ---------- | ------ |")
        for platform, info in summary.items():
            ci = info["success_ci"]
            ci_text = f"{ci[0]:.2f}–{ci[1]:.2f}" if ci else "—"
            lines.append(
                f"| {platform} | {info['n']} | {info['successes']} | {info['success_rate']} | {ci_text} | "
                f"{info['mean_time']} | {info['median_time']} | {info['errors']} |"
            )
        lines.append("")
        lines.append("По заданиям:")
        lines.append("")
        lines.append("| Платформа | Задание | n | Успех, % | Среднее время, с |")
        lines.append("| --------- | ------- | - | -------- | ----------------- |")
        for platform, info in summary.items():
            for task_id, task in info["per_task"].items():
                lines.append(
                    f"| {platform} | {task_id} | {task['n']} | {task['success_rate']} | {task['mean_time']} |"
                )
    elif key == "cardsort":
        summary = summarize_cardsort(rows)
        lines.append("| Платформа | n | Верных раскладок, % | First-click success, % | Проблемные карточки |")
        lines.append("| --------- | - | ------------------- | ---------------------- | ------------------- |")
        for platform, info in summary.items():
            cards = ", ".join(info["failed_cards"]) or "—"
            lines.append(
                f"| {platform} | {info['n']} | {info['correct_rate']} | {info['first_click_rate']} | {cards} |"
            )
    elif key == "treejack":
        summary = summarize_treejack(rows)
        lines.append("| Платформа | n | Completion, % | Direct success, % | Среднее время, с |")
        lines.append("| --------- | - | ------------- | ------------------ | ----------------- |")
        for platform, info in summary.items():
            lines.append(
                f"| {platform} | {info['n']} | {info['completion_rate']} | {info['direct_success_rate']} | {info['mean_time']} |"
            )
    elif key == "expectations":
        summary = summarize_expectations(rows)
        lines.append("| Платформа | n | Совпадений с планом, % | Элементы с обманутыми ожиданиями |")
        lines.append("| --------- | - | ---------------------- | -------------------------------- |")
        for platform, info in summary.items():
            elements = ", ".join(info["mismatched_elements"]) or "—"
            lines.append(f"| {platform} | {info['n']} | {info['match_rate']} | {elements} |")
    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Пересчёт метрик ЛР6")
    parser.add_argument(
        "--data-dir",
        default=str(Path(__file__).resolve().parents[1] / "data"),
        help="Каталог с CSV-файлами",
    )
    parser.add_argument(
        "--prefix",
        default="preliminary_synthetic_",
        help="Префикс имён CSV (например, real_ после реального опроса)",
    )
    parser.add_argument("--out", default="", help="Путь для сохранения markdown-сводки")
    args = parser.parse_args()

    summary, has_real = build_summary(Path(args.data_dir), args.prefix)
    print(summary)
    if args.out:
        Path(args.out).write_text(summary, encoding="utf-8")
        print(f"Сохранено: {args.out}")
    if not has_real:
        print("ВНИМАНИЕ: в файлах только предварительные/синтетические данные — это НЕ результаты реального опроса.")


if __name__ == "__main__":
    main()
