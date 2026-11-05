#!/usr/bin/env python3
"""Проверка локальных ссылок в markdown-документации.

Ищет ссылки вида [текст](путь) и wiki-ссылки [[Страница]].
Внешние URL, якоря и ссылки внутри блоков кода игнорируются.

Запуск из корня вики:
    python scripts/check_links.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {".git", "node_modules", "__pycache__", ".next", "data", "venv", ".venv"}
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
WIKI_RE = re.compile(r"\[\[([^\]|#]+)(?:#[^\]]*)?(?:\|[^\]]*)?\]\]")
FENCE_RE = re.compile(r"```.*?```", re.S)

# Ссылки, унаследованные от предыдущих лабораторных: файлы не входят в репозиторий.
KNOWN_MISSING = {
    "Лабораторная 1.md",
    "Design_Mockups.pdf.md",
    "карта влияния бизнес.jpg.md",
    "п1 карта влияния.jpg.md",
    "карта влияния администрация.jpg.md",
}


def strip_code(text: str) -> str:
    return FENCE_RE.sub("", text)


def iter_markdown() -> list[Path]:
    files = []
    for path in ROOT.rglob("*.md"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        files.append(path)
    return files


def main() -> int:
    missing: list[str] = []
    checked = 0
    for path in iter_markdown():
        text = strip_code(path.read_text(encoding="utf-8", errors="replace"))
        targets = [match.group(1) for match in LINK_RE.finditer(text)]
        targets += [match.group(1).strip() + ".md" for match in WIKI_RE.finditer(text)]
        for raw in targets:
            target = raw.strip().split("#", 1)[0].split("?", 1)[0]
            if not target or target.startswith(("http://", "https://", "mailto:", "tel:")):
                continue
            if target.startswith("/"):
                target = target.lstrip("/")
            if unquote(target) in KNOWN_MISSING:
                continue
            checked += 1
            resolved = (path.parent / unquote(target)).resolve()
            if not resolved.exists():
                missing.append(f"{path.relative_to(ROOT)} -> {raw}")

    print(f"markdown files: {len(iter_markdown())}, links checked: {checked}")
    if missing:
        print("missing targets:")
        for item in missing:
            print(f"  {item}")
        return 1
    print("all local links resolved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
