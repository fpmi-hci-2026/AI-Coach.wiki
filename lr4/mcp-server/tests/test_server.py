"""
Интеграционные тесты адаптера FastMCP (test_server.py).
"""

import gc
import json
import os
import tempfile
import unittest

import core
import server


class TestServerAdapters(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.db_path = self.tmp.name
        self.tmp.close()

        schema = os.path.join(os.path.dirname(__file__), "..", "schema.sql")
        seed = os.path.join(os.path.dirname(__file__), "..", "seed.sql")
        core.init_db(self.db_path, schema, seed)
        server.DB_PATH = self.db_path

    def tearDown(self):
        gc.collect()
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except PermissionError:
                pass

    def test_tool_request_plan_envelope(self):
        """Инструмент request_safe_workout_plan возвращает конверт ok: true."""
        res = server.request_safe_workout_plan(
            user_id=1, target_muscles=["Quadriceps"], duration=45
        )
        self.assertTrue(res["ok"])
        self.assertIn("slots", res["data"])

    def test_resource_profile_json(self):
        """Ресурс profile://user/{id} отдает валидный JSON без пароля."""
        raw = server.resource_user_profile(user_id=1)
        data = json.loads(raw)
        self.assertEqual(data["name"], "Анна")
        self.assertNotIn("password", data)

    def test_resource_safety_rules(self):
        """Ресурс guidelines://safety-rules отдает правила."""
        raw = server.resource_safety_guidelines()
        data = json.loads(raw)
        self.assertIn("injury_flag_matrix", data)

    def test_prompts_render(self):
        """Генерация промптов подставляет аргументы."""
        p = server.workout_consultation(user_id=1, target_muscles="Спина", duration=45)
        self.assertIn("id=1", p)
        self.assertIn("Спина", p)


if __name__ == "__main__":
    unittest.main()