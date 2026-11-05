"""
Бизнес-логика и безопасное ядро AI-ассистента (core.py).
Чистый Python + SQLite без зависимостей от FastMCP.
"""

from __future__ import annotations

from contextlib import contextmanager
import json
import os
import sqlite3
from typing import Any, Dict, Generator, List, Optional


class DomainError(Exception):
    """Исключение предметной области с машиночитаемым кодом ошибки."""
    def __init__(self, code: str, message: str, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}


def get_db_connection(db_path: str) -> sqlite3.Connection:
    """Создаёт подключение к SQLite с поддержкой внешних ключей и строк-словарей."""
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def db_session(db_path: str) -> Generator[sqlite3.Connection, None, None]:
    """Контекстный менеджер, гарантирующий закрытие соединения (критично для Windows)."""
    conn = get_db_connection(db_path)
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path: str, schema_path: str, seed_path: Optional[str] = None) -> None:
    """Инициализирует базу данных схемой и начальными данными."""
    with db_session(db_path) as conn:
        with open(schema_path, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        if seed_path and os.path.exists(seed_path):
            with open(seed_path, "r", encoding="utf-8") as f:
                conn.executescript(f.read())
        conn.commit()


def log_audit(
    conn: sqlite3.Connection,
    actor: str,
    action: str,
    user_id: Optional[int],
    payload: Dict[str, Any],
    status: str,
    detail: Optional[str] = None,
) -> None:
    """Записывает действие агента в журнал аудита с маскированием секретов."""
    def _sanitize(obj: Any) -> Any:
        if isinstance(obj, dict):
            clean = {}
            for k, v in obj.items():
                if any(sec in k.lower() for sec in ["password", "token", "secret", "auth"]):
                    clean[k] = "***"
                else:
                    clean[k] = _sanitize(v)
            return clean
        if isinstance(obj, list):
            return [_sanitize(x) for x in obj]
        return obj

    safe_payload = json.dumps(_sanitize(payload), ensure_ascii=False)
    conn.execute(
        """
        INSERT INTO agent_audit_log (actor, action, user_id, payload, status, detail)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (actor, action, user_id, safe_payload, status, detail),
    )


# ---------------------------------------------------------------------------
# Чтение контекста для Resources
# ---------------------------------------------------------------------------

def get_user_profile(db_path: str, user_id: int) -> Dict[str, Any]:
    """Возвращает профиль пользователя, инвентарь и травмы (без паролей)."""
    with db_session(db_path) as conn:
        user = conn.execute(
            "SELECT id, name, email, role, level FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if not user:
            raise DomainError("USER_NOT_FOUND", f"Пользователь с id={user_id} не найден.")

        equipment = [
            row["name"] for row in conn.execute(
                """
                SELECT e.name FROM equipment e
                JOIN user_equipment ue ON ue.equipment_id = e.id
                WHERE ue.user_id = ?
                """,
                (user_id,),
            )
        ]

        injuries = [
            {"name": row["name"], "flag": row["word"]}
            for row in conn.execute(
                """
                SELECT i.name, i.word FROM injuries i
                JOIN user_injuries ui ON ui.injury_id = i.id
                WHERE ui.user_id = ?
                """,
                (user_id,),
            )
        ]

        return {
            "id": user["id"],
            "name": user["name"],
            "role": user["role"],
            "level": user["level"] or "Beginner",
            "available_equipment": equipment or ["Body Only"],
            "active_injuries": injuries,
        }


def get_safety_guidelines() -> Dict[str, Any]:
    """Возвращает статический справочник правил биомеханической безопасности."""
    return {
        "rules_version": "1.0",
        "description": "Медицинские правила исключения нагрузок по биомеханическим флагам",
        "injury_flag_matrix": {
            "Spine (Позвоночник)": {
                "blocked_flag": "Spine_Load",
                "prohibited": "Осевая нагрузка, становые тяги, приседания со штангой, армейский жим стоя",
                "recommended": "Упражнения с упором грудью, движения с собственным весом на полу",
            },
            "Knee (Колени)": {
                "blocked_flag": "Knee_Load",
                "prohibited": "Глубокие выпады, прыжки, разгибания ног в тренажере с большим весом",
                "recommended": "Ягодичный мост, румынская тяга с легким весом, планка",
            },
            "Shoulder (Плечи)": {
                "blocked_flag": "Overhead_Mvmt",
                "prohibited": "Жимы над головой, тяга штанги к подбородку, глубокие отжимания на брусьях",
                "recommended": "Разведения в наклоне, подтягивания нейтральным хватом, жим на горизонтальной скамье",
            },
        },
        "agent_instructions": (
            "1. Никогда не отменяйте ограничения пользователя. "
            "2. При жалобах на боль сразу предлагайте замену упражнения. "
            "3. Не ставьте медицинских диагнозов."
        ),
    }


def get_recent_sessions(db_path: str, user_id: int, limit: int = 5) -> List[Dict[str, Any]]:
    """Возвращает недавние тренировки пользователя с оценками и пропусками."""
    with db_session(db_path) as conn:
        workouts = conn.execute(
            """
            SELECT id, date, plan_data FROM workout_history
            WHERE user_id = ? ORDER BY date DESC LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()

        results = []
        for w in workouts:
            items = conn.execute(
                """
                SELECT wi.id, wi."order" as order_num, wi.slot_type, wi.is_skipped,
                       e.title as exercise_title, f.rating, f.comment
                FROM workout_items wi
                JOIN exercises e ON e.id = wi.exercise_id
                LEFT JOIN feedback f ON f.workout_item_id = wi.id
                WHERE wi.workout_history_id = ?
                ORDER BY wi."order"
                """,
                (w["id"],),
            ).fetchall()

            results.append({
                "workout_id": w["id"],
                "date": w["date"],
                "items": [
                    {
                        "workout_item_id": it["id"],
                        "order": it["order_num"],
                        "slot_type": it["slot_type"],
                        "exercise": it["exercise_title"],
                        "is_skipped": bool(it["is_skipped"]),
                        "rating": it["rating"],
                        "comment": it["comment"],
                    }
                    for it in items
                ],
            })
        return results


# ---------------------------------------------------------------------------
# Агентские инструменты (Tools)
# ---------------------------------------------------------------------------

def generate_safe_workout_plan(
    db_path: str,
    user_id: int,
    target_muscles: List[str],
    duration: int,
    intensity_preference: Optional[str] = None,
    actor: str = "mcp-agent",
) -> Dict[str, Any]:
    """Детерминированная генерация безопасного плана тренировки с сохранением в БД."""
    payload = {
        "user_id": user_id,
        "target_muscles": target_muscles,
        "duration": duration,
        "intensity": intensity_preference,
    }

    if not target_muscles:
        raise DomainError("VALIDATION_ERROR", "Список целевых мышц не может быть пустым.")
    if duration < 30 or duration > 120:
        raise DomainError("VALIDATION_ERROR", "Длительность тренировки должна составлять от 30 до 120 минут.")

    profile = get_user_profile(db_path, user_id)
    blocked_flags = {inj["flag"] for inj in profile["active_injuries"]}

    with db_session(db_path) as conn:
        try:
            available_time = duration - 10
            total_slots = max(len(target_muscles), min(12, available_time // 9))

            selected_slots = []
            order = 1

            for muscle in target_muscles:
                rows = conn.execute(
                    "SELECT id, title, body_part, equipment, is_compound, features FROM exercises WHERE body_part = ?",
                    (muscle,),
                ).fetchall()

                safe_candidates = []
                for r in rows:
                    features = json.loads(r["features"]) if r["features"] else {}
                    if any(features.get(flag, 0) == 1 for flag in blocked_flags):
                        continue
                    if r["equipment"] != "Body Only" and r["equipment"] not in profile["available_equipment"]:
                        continue
                    safe_candidates.append(r)

                if not safe_candidates:
                    raise DomainError(
                        "NO_SAFE_EXERCISES",
                        f"Не найдено безопасных упражнений для мышцы '{muscle}' с учётом ваших ограничений и инвентаря.",
                        {"muscle": muscle, "blocked_flags": list(blocked_flags)},
                    )

                safe_candidates.sort(key=lambda x: x["is_compound"], reverse=True)
                chosen = safe_candidates[0]

                selected_slots.append({
                    "order": order,
                    "exercise_id": chosen["id"],
                    "title": chosen["title"],
                    "slot_type": "Compound" if chosen["is_compound"] else "Isolation",
                    "equipment": chosen["equipment"],
                    "reason": f"Таргетинг на {muscle} с проверкой безопасности",
                })
                order += 1

            cur = conn.cursor()
            cur.execute(
                "INSERT INTO workout_history (user_id, plan_data) VALUES (?, ?)",
                (user_id, json.dumps(payload, ensure_ascii=False)),
            )
            workout_id = cur.lastrowid

            for slot in selected_slots:
                cur.execute(
                    """
                    INSERT INTO workout_items (workout_history_id, exercise_id, "order", slot_type, is_skipped)
                    VALUES (?, ?, ?, ?, 0)
                    """,
                    (workout_id, slot["exercise_id"], slot["order"], slot["slot_type"]),
                )
                slot["workout_item_id"] = cur.lastrowid

            log_audit(conn, actor, "request_safe_workout_plan", user_id, payload, "success")
            conn.commit()

            return {
                "workout_id": workout_id,
                "user": profile["name"],
                "applied_safety_constraints": [inj["name"] for inj in profile["active_injuries"]],
                "blocked_load_flags": list(blocked_flags),
                "plan_summary": {"total_slots": len(selected_slots), "estimated_duration": duration},
                "slots": selected_slots,
                "cooldown": [{"exercise": "Растяжка целевых мышц", "type": "Stretching"}],
            }

        except Exception as e:
            conn.rollback()
            log_audit(conn, actor, "request_safe_workout_plan", user_id, payload, "error", str(e))
            conn.commit()
            if isinstance(e, DomainError):
                raise e
            raise DomainError("INTERNAL_ERROR", f"Сбой генерации плана: {e}")


def find_exercise_replacement(
    db_path: str,
    user_id: int,
    workout_item_id: int,
    reason: Optional[str] = None,
    actor: str = "mcp-agent",
) -> Dict[str, Any]:
    """Подбирает безопасное альтернативное упражнение для слота тренировки."""
    payload = {"user_id": user_id, "workout_item_id": workout_item_id, "reason": reason}

    profile = get_user_profile(db_path, user_id)
    blocked_flags = {inj["flag"] for inj in profile["active_injuries"]}

    with db_session(db_path) as conn:
        item = conn.execute(
            """
            SELECT wi.id, wi.exercise_id, wi.slot_type, wh.user_id, e.body_part, e.title
            FROM workout_items wi
            JOIN workout_history wh ON wh.id = wi.workout_history_id
            JOIN exercises e ON e.id = wi.exercise_id
            WHERE wi.id = ?
            """,
            (workout_item_id,),
        ).fetchone()

        if not item:
            raise DomainError("WORKOUT_ITEM_NOT_FOUND", f"Элемент плана с id={workout_item_id} не найден.")
        if item["user_id"] != user_id:
            log_audit(conn, actor, "find_exercise_replacement", user_id, payload, "denied", "Чужой слот")
            conn.commit()
            raise DomainError("FORBIDDEN", "Запрещено изменять тренировку другого пользователя.")

        candidates = conn.execute(
            "SELECT id, title, equipment, is_compound, features FROM exercises WHERE body_part = ? AND id != ?",
            (item["body_part"], item["exercise_id"]),
        ).fetchall()

        safe_alts = []
        for c in candidates:
            features = json.loads(c["features"]) if c["features"] else {}
            if any(features.get(flag, 0) == 1 for flag in blocked_flags):
                continue
            if c["equipment"] != "Body Only" and c["equipment"] not in profile["available_equipment"]:
                continue
            safe_alts.append(c)

        if not safe_alts:
            raise DomainError("NO_SAFE_EXERCISES", f"Нет безопасных альтернатив для '{item['title']}'.")

        replacement = safe_alts[0]
        conn.execute(
            "UPDATE workout_items SET exercise_id = ? WHERE id = ?",
            (replacement["id"], workout_item_id),
        )

        log_audit(conn, actor, "find_exercise_replacement", user_id, payload, "success")
        conn.commit()

        return {
            "workout_item_id": workout_item_id,
            "original_exercise": item["title"],
            "replacement_exercise": {
                "id": replacement["id"],
                "title": replacement["title"],
                "equipment": replacement["equipment"],
            },
            "safety_note": "Упражнение заменено с сохранением целевой мышечной группы и ограничений здоровья.",
        }


def log_coaching_feedback(
    db_path: str,
    user_id: int,
    workout_item_id: int,
    perceived_effort: int,
    comment: Optional[str] = None,
    actor: str = "mcp-agent",
) -> Dict[str, Any]:
    """Сохраняет субъективную оценку RPE (1-10) или пропуск (-1)."""
    payload = {
        "user_id": user_id,
        "workout_item_id": workout_item_id,
        "rating": perceived_effort,
        "comment": comment,
    }

    if perceived_effort != -1 and not (1 <= perceived_effort <= 10):
        raise DomainError("VALIDATION_ERROR", "Оценка effort должна быть от 1 до 10 (или -1 для пропуска).")

    with db_session(db_path) as conn:
        item = conn.execute(
            """
            SELECT wi.id, wh.user_id FROM workout_items wi
            JOIN workout_history wh ON wh.id = wi.workout_history_id
            WHERE wi.id = ?
            """,
            (workout_item_id,),
        ).fetchone()

        if not item:
            raise DomainError("WORKOUT_ITEM_NOT_FOUND", f"Элемент с id={workout_item_id} не найден.")
        if item["user_id"] != user_id:
            log_audit(conn, actor, "log_coaching_feedback", user_id, payload, "denied", "Чужой слот")
            conn.commit()
            raise DomainError("FORBIDDEN", "Нельзя оценивать чужую тренировку.")

        if perceived_effort == -1:
            conn.execute("UPDATE workout_items SET is_skipped = 1 WHERE id = ?", (workout_item_id,))

        conn.execute(
            """
            INSERT INTO feedback (user_id, workout_item_id, rating, comment)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(workout_item_id) DO UPDATE SET
                rating = excluded.rating,
                comment = excluded.comment,
                timestamp = CURRENT_TIMESTAMP
            """,
            (user_id, workout_item_id, perceived_effort, comment),
        )

        log_audit(conn, actor, "log_coaching_feedback", user_id, payload, "success")
        conn.commit()

        return {"success": True, "workout_item_id": workout_item_id, "is_skipped": perceived_effort == -1}


def register_injury_constraint(
    db_path: str,
    user_id: int,
    injury_name: str,
    actor: str = "mcp-agent",
) -> Dict[str, Any]:
    """Добавляет новое медицинское ограничение в профиль пользователя."""
    payload = {"user_id": user_id, "injury_name": injury_name}

    with db_session(db_path) as conn:
        user = conn.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone()
        if not user:
            raise DomainError("USER_NOT_FOUND", f"Пользователь с id={user_id} не найден.")

        injury = conn.execute("SELECT id, name, word FROM injuries WHERE name = ?", (injury_name,)).fetchone()
        if not injury:
            raise DomainError("UNKNOWN_INJURY", f"Ограничение '{injury_name}' отсутствует в медицинском классификаторе.")

        existing = conn.execute(
            "SELECT 1 FROM user_injuries WHERE user_id = ? AND injury_id = ?",
            (user_id, injury["id"]),
        ).fetchone()

        if existing:
            raise DomainError("INJURY_ALREADY_EXISTS", f"Ограничение '{injury_name}' уже привязано к профилю.")

        conn.execute("INSERT INTO user_injuries (user_id, injury_id) VALUES (?, ?)", (user_id, injury["id"]))
        log_audit(conn, actor, "register_injury_constraint", user_id, payload, "success")
        conn.commit()

        return {
            "success": True,
            "user_id": user_id,
            "registered_injury": injury["name"],
            "safety_flag": injury["word"],
            "note": "Ограничение активно. Все последующие планы будут исключать нагрузку по данному флагу.",
        }