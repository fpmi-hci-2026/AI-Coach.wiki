-- ============================================================================
-- AI Fitness Coach — mock-БД MCP-сервера (SQLite)
-- Файл: lr4/mcp-server/schema.sql
-- Назначение: автономная БД для MVP MCP-сервера. Повторяет логическую модель
-- PostgreSQL в упрощённом виде; JSON-поля хранятся как TEXT.
-- ============================================================================

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name            TEXT    NOT NULL,
    email           TEXT    NOT NULL UNIQUE,
    role            TEXT    NOT NULL DEFAULT 'user' CHECK (role IN ('user', 'admin')),
    password_hash   TEXT    NOT NULL DEFAULT 'mock',
    level           TEXT    CHECK (level IS NULL OR level IN ('Beginner', 'Intermediate', 'Expert'))
);

CREATE TABLE IF NOT EXISTS equipment (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL UNIQUE,
    word    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS injuries (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    name    TEXT NOT NULL UNIQUE,
    word    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS user_equipment (
    user_id       INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    equipment_id  INTEGER NOT NULL REFERENCES equipment (id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, equipment_id)
);

CREATE TABLE IF NOT EXISTS user_injuries (
    user_id     INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    injury_id   INTEGER NOT NULL REFERENCES injuries (id) ON DELETE CASCADE,
    PRIMARY KEY (user_id, injury_id)
);

CREATE TABLE IF NOT EXISTS exercises (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title        TEXT    NOT NULL,
    "desc"       TEXT,
    body_part    TEXT    NOT NULL,
    equipment    TEXT    NOT NULL,
    level        TEXT    NOT NULL CHECK (level IN ('Beginner', 'Intermediate', 'Expert')),
    type         TEXT    NOT NULL,
    is_compound  INTEGER NOT NULL DEFAULT 0 CHECK (is_compound IN (0, 1)),
    features     TEXT    NOT NULL DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS ix_exercises_body_part ON exercises (body_part);
CREATE INDEX IF NOT EXISTS ix_exercises_equipment ON exercises (equipment);
CREATE INDEX IF NOT EXISTS ix_exercises_level ON exercises (level);

CREATE TABLE IF NOT EXISTS saved_plans (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    plan_data  TEXT    NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS workout_history (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    date       TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    plan_data  TEXT    NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS workout_items (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    workout_history_id  INTEGER NOT NULL REFERENCES workout_history (id) ON DELETE CASCADE,
    exercise_id         INTEGER NOT NULL REFERENCES exercises (id) ON DELETE CASCADE,
    "order"             INTEGER NOT NULL CHECK ("order" > 0),
    slot_type           TEXT    NOT NULL,
    is_skipped          INTEGER NOT NULL DEFAULT 0 CHECK (is_skipped IN (0, 1))
);

CREATE INDEX IF NOT EXISTS ix_workout_items_history ON workout_items (workout_history_id, "order");

CREATE TABLE IF NOT EXISTS feedback (
    id                    INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id               INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    workout_item_id       INTEGER NOT NULL UNIQUE REFERENCES workout_items (id) ON DELETE CASCADE,
    timestamp             TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    rating                INTEGER NOT NULL CHECK (rating BETWEEN -1 AND 10),
    perceived_difficulty  TEXT,
    comment               TEXT
);

CREATE TABLE IF NOT EXISTS difficulty_level_words (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    word            TEXT    NOT NULL UNIQUE,
    difficulty_mod  REAL    NOT NULL CHECK (difficulty_mod >= 0)
);

CREATE TABLE IF NOT EXISTS system_settings (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT    NOT NULL,
    weight_body    REAL    NOT NULL DEFAULT 0.6 CHECK (weight_body >= 0),
    weight_equip   REAL    NOT NULL DEFAULT 0.3 CHECK (weight_equip >= 0),
    weight_level   REAL    NOT NULL DEFAULT 0.4 CHECK (weight_level >= 0),
    is_active      INTEGER NOT NULL DEFAULT 0 CHECK (is_active IN (0, 1))
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_system_settings_one_active
    ON system_settings (is_active) WHERE is_active = 1;

-- Заглушка для паритета с PostgreSQL: MCP-сервер не выполняет сброс пароля,
-- таблица нужна, чтобы mock-БД повторяла физическую модель 1:1.
CREATE TABLE IF NOT EXISTS password_reset_tokens (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    token_hash  TEXT    NOT NULL UNIQUE,
    expires_at  TEXT    NOT NULL,
    used_at     TEXT,
    created_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS ix_password_reset_user
    ON password_reset_tokens (user_id, expires_at DESC);

CREATE TABLE IF NOT EXISTS agent_audit_log (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    actor       TEXT    NOT NULL DEFAULT 'mcp-agent',
    action      TEXT    NOT NULL,
    user_id     INTEGER REFERENCES users (id) ON DELETE SET NULL,
    payload     TEXT    NOT NULL DEFAULT '{}',
    status      TEXT    NOT NULL CHECK (status IN ('success', 'error', 'denied')),
    detail      TEXT,
    created_at  TEXT    NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE INDEX IF NOT EXISTS ix_agent_audit_created ON agent_audit_log (created_at DESC);
CREATE INDEX IF NOT EXISTS ix_agent_audit_action ON agent_audit_log (action, created_at DESC);
