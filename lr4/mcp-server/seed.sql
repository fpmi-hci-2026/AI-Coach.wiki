-- ============================================================================
-- AI Fitness Coach — демонстрационные данные для MCP-сервера (SQLite)
-- Файл: lr4/mcp-server/seed.sql
-- Идемпотентно: повторный запуск не создаёт дубликаты.
-- ============================================================================

-- ---------------------------------------------------------------------------
-- 1. Пользователи
-- ---------------------------------------------------------------------------
INSERT OR IGNORE INTO users (id, name, email, role, password_hash, level) VALUES
    (1, 'Анна',  'anna@example.com',  'user',  'mock', 'Beginner'),
    (2, 'Игорь', 'igor@example.com',  'user',  'mock', 'Expert'),
    (3, 'Методист', 'admin@example.com', 'admin', 'mock', 'Intermediate');

-- ---------------------------------------------------------------------------
-- 2. Справочники
-- ---------------------------------------------------------------------------
INSERT OR IGNORE INTO equipment (id, name, word) VALUES
    (1, 'Body Only', 'Body Only'),
    (2, 'Dumbbell', 'Dumbbell'),
    (3, 'Barbell', 'Barbell'),
    (4, 'Cable', 'Cable'),
    (5, 'Machine', 'Machine'),
    (6, 'Kettlebells', 'Kettlebells'),
    (7, 'Bands', 'Bands'),
    (8, 'Exercise Ball', 'Exercise Ball');

INSERT OR IGNORE INTO injuries (id, name, word) VALUES
    (1, 'Knee (Колени)', 'Knee_Load'),
    (2, 'Spine (Позвоночник)', 'Spine_Load'),
    (3, 'Shoulder (Плечи)', 'Overhead_Mvmt');

-- ---------------------------------------------------------------------------
-- 3. Профили пользователей
-- ---------------------------------------------------------------------------
INSERT OR IGNORE INTO user_equipment (user_id, equipment_id) VALUES
    (1, 1), (1, 2), (1, 7),
    (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6);

INSERT OR IGNORE INTO user_injuries (user_id, injury_id) VALUES
    (1, 2);

-- ---------------------------------------------------------------------------
-- 4. Каталог упражнений (features — JSON-строка)
-- ---------------------------------------------------------------------------
INSERT OR IGNORE INTO exercises (id, title, "desc", body_part, equipment, level, type, is_compound, features) VALUES
    (1,  'Приседания с собственным весом', 'Базовое упражнение для ног и ягодиц', 'Quadriceps', 'Body Only', 'Beginner', 'Strength', 1,
         '{"Spine_Load":0,"Knee_Load":1,"Overhead_Mvmt":0}'),
    (2,  'Жим ногами', 'Тренажёр, щадящая нагрузка на спину', 'Quadriceps', 'Machine', 'Intermediate', 'Strength', 1,
         '{"Spine_Load":0,"Knee_Load":1,"Overhead_Mvmt":0}'),
    (3,  'Выпады', 'Одностороннее упражнение для ног', 'Quadriceps', 'Body Only', 'Intermediate', 'Strength', 1,
         '{"Spine_Load":0,"Knee_Load":1,"Overhead_Mvmt":0}'),
    (4,  'Румынская тяга', 'Упражнение для задней поверхности бедра', 'Hamstrings', 'Barbell', 'Intermediate', 'Strength', 1,
         '{"Spine_Load":1,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (5,  'Ягодичный мост', 'Изолирующее упражнение для ягодиц', 'Glutes', 'Body Only', 'Beginner', 'Strength', 0,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (6,  'Отведения ноги в кроссовере', 'Изоляция средней ягодичной мышцы', 'Glutes', 'Cable', 'Intermediate', 'Strength', 0,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (7,  'Отжимания', 'Базовое упражнение для груди и трицепса', 'Chest', 'Body Only', 'Beginner', 'Strength', 1,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (8,  'Жим гантелей лёжа', 'Жим в горизонтальной плоскости', 'Chest', 'Dumbbell', 'Intermediate', 'Strength', 1,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (9,  'Тяга верхнего блока', 'Вертикальная тяга для спины', 'Back', 'Cable', 'Beginner', 'Strength', 1,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (10, 'Подтягивания', 'Базовое упражнение для спины', 'Back', 'Body Only', 'Expert', 'Strength', 1,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":1}'),
    (11, 'Тяга штанги в наклоне', 'Горизонтальная тяга', 'Back', 'Barbell', 'Intermediate', 'Strength', 1,
         '{"Spine_Load":1,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (12, 'Махи гантелями в стороны', 'Изоляция средних дельт', 'Shoulders', 'Dumbbell', 'Intermediate', 'Strength', 0,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":1}'),
    (13, 'Жим гантелей над головой', 'Вертикальный жим', 'Shoulders', 'Dumbbell', 'Intermediate', 'Strength', 1,
         '{"Spine_Load":1,"Knee_Load":0,"Overhead_Mvmt":1}'),
    (14, 'Планка', 'Статическое упражнение для корпуса', 'Core', 'Body Only', 'Beginner', 'Strength', 0,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (15, 'Скручивания', 'Динамическое упражнение для пресса', 'Core', 'Body Only', 'Beginner', 'Strength', 0,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (16, 'Бег на месте', 'Кардио-разминка', 'Cardio', 'Body Only', 'Beginner', 'Cardio', 0,
         '{"Spine_Load":0,"Knee_Load":1,"Overhead_Mvmt":0}'),
    (17, 'Растяжка квадрицепса', 'Спокойное растяжение после нагрузки', 'Quadriceps', 'Body Only', 'Beginner', 'Stretching', 0,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (18, 'Растяжка подколенных', 'Растяжение задней поверхности бедра', 'Hamstrings', 'Body Only', 'Beginner', 'Stretching', 0,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (19, 'Кошка-корова', 'Мягкая мобилизация позвоночника', 'Core', 'Body Only', 'Beginner', 'Stretching', 0,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (20, 'Ягодичная растяжка', 'Растяжение ягодичных мышц', 'Glutes', 'Body Only', 'Beginner', 'Stretching', 0,
         '{"Spine_Load":0,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (21, 'Жим штанги стоя', 'Тяжёлое вертикальное жимовое движение', 'Shoulders', 'Barbell', 'Expert', 'Strength', 1,
         '{"Spine_Load":1,"Knee_Load":0,"Overhead_Mvmt":1}'),
    (22, 'Приседания с гантелями', 'Приседания с дополнительным весом', 'Quadriceps', 'Dumbbell', 'Beginner', 'Strength', 1,
         '{"Spine_Load":0,"Knee_Load":1,"Overhead_Mvmt":0}'),
    (23, 'Тяга гантели одной рукой', 'Односторонняя тяга с опорой', 'Back', 'Dumbbell', 'Beginner', 'Strength', 1,
         '{"Spine_Load":1,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (24, 'Ягодичный мост со штангой', 'Упражнение для ягодиц с отягощением', 'Glutes', 'Barbell', 'Intermediate', 'Strength', 1,
         '{"Spine_Load":1,"Knee_Load":0,"Overhead_Mvmt":0}'),
    (25, 'Велосипед', 'Кардио на тренажёре', 'Cardio', 'Machine', 'Beginner', 'Cardio', 0,
         '{"Spine_Load":0,"Knee_Load":1,"Overhead_Mvmt":0}');

-- ---------------------------------------------------------------------------
-- 5. Настройки модели и слова сложности
-- ---------------------------------------------------------------------------
INSERT OR IGNORE INTO difficulty_level_words (id, word, difficulty_mod) VALUES
    (1, 'one arm', 1.0),
    (2, 'one leg', 1.0),
    (3, 'weighted', 0.5),
    (4, 'decline', 1.0),
    (5, 'incline', 0.3),
    (6, 'side to side', 0.6),
    (7, 'alternating', 0.4),
    (8, 'plyo', 1.0),
    (9, 'explosive', 1.0),
    (10, 'clapping', 1.5),
    (11, 'behind the neck', 0.8),
    (12, 'wide grip', 0.2);

INSERT OR IGNORE INTO system_settings (id, name, weight_body, weight_equip, weight_level, is_active) VALUES
    (1, 'Стандартные веса', 0.6, 0.3, 0.4, 1);
