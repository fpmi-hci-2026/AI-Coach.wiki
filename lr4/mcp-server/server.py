"""
MCP-сервер AI-фитнес-ассистента (server.py).
Тонкий адаптер FastMCP: 4 Tools, 3 Resources, 3 Prompts.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional
from mcp.server.fastmcp import FastMCP

import core

DB_PATH = os.environ.get("MCP_DB_PATH", os.path.join(os.path.dirname(__file__), "data", "fitness.db"))
ACTOR_NAME = os.environ.get("MCP_ACTOR", "mcp-agent")

# Гарантируем наличие БД при старте
schema_file = os.path.join(os.path.dirname(__file__), "schema.sql")
seed_file = os.path.join(os.path.dirname(__file__), "seed.sql")
if not os.path.exists(DB_PATH) and os.path.exists(schema_file):
    core.init_db(DB_PATH, schema_file, seed_file)

mcp = FastMCP("ai-fitness-coach")


def _envelope_error(e: core.DomainError) -> Dict[str, Any]:
    return {"ok": False, "error": {"code": e.code, "message": e.message, "details": e.details}}


# ===========================================================================
# 1. MCP RESOURCES (Контекст для агента)
# ===========================================================================

@mcp.resource("profile://user/{user_id}")
def resource_user_profile(user_id: int) -> str:
    """Профиль атлета: уровень, инвентарь и медицинские ограничения (без паролей)."""
    try:
        data = core.get_user_profile(DB_PATH, user_id)
        return json.dumps(data, ensure_ascii=False, indent=2)
    except core.DomainError as e:
        return json.dumps(_envelope_error(e), ensure_ascii=False)


@mcp.resource("guidelines://safety-rules")
def resource_safety_guidelines() -> str:
    """Биомеханический справочник соответствия травм и запрещённых нагрузок."""
    data = core.get_safety_guidelines()
    return json.dumps(data, ensure_ascii=False, indent=2)


@mcp.resource("history://user/{user_id}/recent-sessions")
def resource_recent_sessions(user_id: int) -> str:
    """История недавних тренировок с оценками и фактами пропусков."""
    try:
        data = core.get_recent_sessions(DB_PATH, user_id, limit=5)
        return json.dumps({"user_id": user_id, "recent_workouts": data}, ensure_ascii=False, indent=2)
    except core.DomainError as e:
        return json.dumps(_envelope_error(e), ensure_ascii=False)


# ===========================================================================
# 2. MCP TOOLS (Целевые действия ассистента)
# ===========================================================================

@mcp.tool()
def request_safe_workout_plan(
    user_id: int,
    target_muscles: List[str],
    duration: int,
    intensity_preference: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Запросить генерацию безопасного плана тренировки у математического ядра.
    Ядро проверяет ограничения профиля и исключает опасные упражнения.
    """
    try:
        res = core.generate_safe_workout_plan(
            DB_PATH, user_id, target_muscles, duration, intensity_preference, actor=ACTOR_NAME
        )
        return {"ok": True, "data": res}
    except core.DomainError as e:
        return _envelope_error(e)


@mcp.tool()
def find_exercise_replacement(
    user_id: int,
    workout_item_id: int,
    reason: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Подобрать безопасное альтернативное упражнение при боли или отсутствии инвентаря.
    Автоматически обновляет слот тренировки.
    """
    try:
        res = core.find_exercise_replacement(
            DB_PATH, user_id, workout_item_id, reason, actor=ACTOR_NAME
        )
        return {"ok": True, "data": res}
    except core.DomainError as e:
        return _envelope_error(e)


@mcp.tool()
def log_coaching_feedback(
    user_id: int,
    workout_item_id: int,
    perceived_effort: int,
    comment: Optional[str] = None,
) -> Dict[str, Any]:
    """
    Зафиксировать субъективную оценку нагрузки по шкале RPE (1-10) или пропуск (-1).
    """
    try:
        res = core.log_coaching_feedback(
            DB_PATH, user_id, workout_item_id, perceived_effort, comment, actor=ACTOR_NAME
        )
        return {"ok": True, "data": res}
    except core.DomainError as e:
        return _envelope_error(e)


@mcp.tool()
def register_injury_constraint(
    user_id: int,
    injury_name: str,
) -> Dict[str, Any]:
    """
    Зарегистрировать новое медицинское ограничение (травму) со слов пользователя.
    """
    try:
        res = core.register_injury_constraint(
            DB_PATH, user_id, injury_name, actor=ACTOR_NAME
        )
        return {"ok": True, "data": res}
    except core.DomainError as e:
        return _envelope_error(e)


# ===========================================================================
# 3. MCP PROMPTS (Сценарии коучинга)
# ===========================================================================

@mcp.prompt()
def workout_consultation(user_id: int, target_muscles: str, duration: int) -> str:
    """Сценарий предтренировочного брифинга и безопасной генерации."""
    return f"""
Вы — профессиональный AI-тренер. Ваша задача — провести консультацию и составить план.
Пользователь: id={user_id}. Желаемые мышцы: {target_muscles}. Время: {duration} мин.

Инструкция:
1. Прочитайте ресурс profile://user/{user_id} и сверьте ограничения с guidelines://safety-rules.
2. Вызовите инструмент request_safe_workout_plan.
3. Презентуйте план пользователю. Обязательно объясните, какие упражнения были исключены ради безопасности спины/суставов.
    """.strip()


@mcp.prompt()
def exercise_troubleshooting(user_id: int, workout_item_id: int, discomfort_description: str) -> str:
    """Сценарий адаптации упражнения при возникновении дискомфорта или боли."""
    return f"""
Пользователь id={user_id} жалуется на дискомфорт при выполнении слота {workout_item_id}:
Жалоба: "{discomfort_description}".

Инструкция:
1. Успокойте пользователя и порекомендуйте немедленно прекратить подход через боль.
2. Вызовите find_exercise_replacement(user_id={user_id}, workout_item_id={workout_item_id}, reason="{discomfort_description}").
3. Объясните технику предложенного альтернативного упражнения.
    """.strip()


@mcp.prompt()
def post_workout_debrief(user_id: int, workout_id: int) -> str:
    """Сценарий опроса после тренировки и фиксации усталости."""
    return f"""
Проведите краткий опрос пользователя id={user_id} по завершённой тренировке {workout_id}.
Спросите:
1. Насколько тяжело дались подходы по шкале от 1 до 10?
2. Были ли боли или дискомфорт в суставах?
После ответа вызовите log_coaching_feedback для сохранения данных.
    """.strip()


if __name__ == "__main__":
    transport = os.environ.get("MCP_TRANSPORT", "stdio").lower()
    if transport == "http":
        import uvicorn
        port = int(os.environ.get("MCP_PORT", "8000"))
        host = os.environ.get("MCP_HOST", "127.0.0.1")
        # Запуск HTTP транспорта
        app = mcp.streamable_http_app()
        uvicorn.run(app, host=host, port=port)
    else:
        mcp.run(transport="stdio")