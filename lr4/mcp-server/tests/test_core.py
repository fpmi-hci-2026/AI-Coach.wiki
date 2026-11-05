"""
Тесты бизнес-логики и правил безопасности (test_core.py).
"""

import gc
import os
import tempfile
import unittest

import core


class TestCoreDomain(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.db_path = self.tmp.name
        self.tmp.close()

        schema = os.path.join(os.path.dirname(__file__), "..", "schema.sql")
        seed = os.path.join(os.path.dirname(__file__), "..", "seed.sql")
        core.init_db(self.db_path, schema, seed)

    def tearDown(self):
        gc.collect()
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except PermissionError:
                pass

    def test_profile_no_secrets(self):
        """Профиль не содержит password_hash или системных секретов."""
        profile = core.get_user_profile(self.db_path, 1)
        self.assertEqual(profile["name"], "Анна")
        self.assertNotIn("password_hash", profile)
        self.assertNotIn("password", profile)

    def test_generate_excludes_spine_load_for_anna(self):
        """Анна с ограничением позвоночника получает план БЕЗ флага Spine_Load."""
        res = core.generate_safe_workout_plan(
            self.db_path,
            user_id=1,
            target_muscles=["Quadriceps", "Glutes"],
            duration=45,
        )
        self.assertIn("Spine_Load", res["blocked_load_flags"])
        self.assertTrue(len(res["slots"]) >= 2)
        for slot in res["slots"]:
            self.assertNotEqual(slot["title"], "Приседания со штангой")

    def test_validation_errors(self):
        """Проверка валидации длительности и пустого списка мышц."""
        with self.assertRaises(core.DomainError) as ctx:
            core.generate_safe_workout_plan(self.db_path, 1, [], 45)
        self.assertEqual(ctx.exception.code, "VALIDATION_ERROR")

        with self.assertRaises(core.DomainError) as ctx:
            core.generate_safe_workout_plan(self.db_path, 1, ["Chest"], 15)
        self.assertEqual(ctx.exception.code, "VALIDATION_ERROR")

    def test_exercise_replacement_workflow(self):
        """Замена упражнения подбирает корректную альтернативу."""
        plan = core.generate_safe_workout_plan(self.db_path, 1, ["Quadriceps"], 45)
        item_id = plan["slots"][0]["workout_item_id"]

        rep = core.find_exercise_replacement(self.db_path, 1, item_id, reason="Дискомфорт")
        self.assertTrue(rep["replacement_exercise"]["title"])
        self.assertNotEqual(rep["original_exercise"], rep["replacement_exercise"]["title"])

    def test_feedback_and_skip(self):
        """Фиксация RPE-оценки и пропуск при rating=-1."""
        plan = core.generate_safe_workout_plan(self.db_path, 1, ["Quadriceps"], 45)
        item_id = plan["slots"][0]["workout_item_id"]

        fb = core.log_coaching_feedback(self.db_path, 1, item_id, perceived_effort=8, comment="Отлично")
        self.assertTrue(fb["success"])
        self.assertFalse(fb["is_skipped"])

        fb_skip = core.log_coaching_feedback(self.db_path, 1, item_id, perceived_effort=-1)
        self.assertTrue(fb_skip["is_skipped"])

    def test_forbidden_for_other_user(self):
        """Запрещено изменять чужую тренировку."""
        plan = core.generate_safe_workout_plan(self.db_path, 1, ["Quadriceps"], 45)
        item_id = plan["slots"][0]["workout_item_id"]

        with self.assertRaises(core.DomainError) as ctx:
            core.log_coaching_feedback(self.db_path, user_id=2, workout_item_id=item_id, perceived_effort=5)
        self.assertEqual(ctx.exception.code, "FORBIDDEN")

    def test_register_injury(self):
        """Регистрация нового ограничения."""
        res = core.register_injury_constraint(self.db_path, user_id=2, injury_name="Knee (Колени)")
        self.assertTrue(res["success"])
        self.assertEqual(res["safety_flag"], "Knee_Load")


if __name__ == "__main__":
    unittest.main()