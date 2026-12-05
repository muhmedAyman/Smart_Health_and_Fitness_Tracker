-- SQLite schema used by the Phase 4 prototype.
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS users (
  user_id INTEGER PRIMARY KEY AUTOINCREMENT,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  date_of_birth DATE,
  height_cm REAL,
  preferred_units VARCHAR(20) DEFAULT 'metric'
);
CREATE TABLE IF NOT EXISTS fitness_goals (
  goal_id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
  goal_type VARCHAR(30) NOT NULL,
  target_value REAL NOT NULL,
  start_date DATE,
  end_date DATE
);
CREATE TABLE IF NOT EXISTS workouts (
  workout_id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
  workout_date DATE NOT NULL,
  workout_type VARCHAR(50) NOT NULL,
  duration_min INTEGER NOT NULL CHECK(duration_min > 0),
  notes TEXT
);
CREATE TABLE IF NOT EXISTS weight_records (
  record_id INTEGER PRIMARY KEY AUTOINCREMENT,
  user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
  record_date DATE NOT NULL,
  weight_value REAL NOT NULL CHECK(weight_value > 0)
);
CREATE INDEX IF NOT EXISTS idx_workouts_user_date ON workouts(user_id, workout_date);
CREATE INDEX IF NOT EXISTS idx_weight_user_date ON weight_records(user_id, record_date);
