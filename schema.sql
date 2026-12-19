-- Fresh SQLite schema. ORM in src/app/models.py is the canonical application definition.
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS users (
 user_id INTEGER PRIMARY KEY, name VARCHAR(100) NOT NULL, email VARCHAR(255) NOT NULL UNIQUE,
 password_hash VARCHAR(255) NOT NULL, date_of_birth DATE, height_cm FLOAT, preferred_units VARCHAR(20) NOT NULL DEFAULT 'metric'
);
CREATE TABLE IF NOT EXISTS password_reset_tokens (
 token_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 token_hash VARCHAR(255) NOT NULL UNIQUE, expires_at DATETIME NOT NULL, used BOOLEAN NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS fitness_goals (
 goal_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 goal_type VARCHAR(30) NOT NULL, target_value FLOAT NOT NULL, start_date DATE NOT NULL DEFAULT CURRENT_DATE, end_date DATE
);
CREATE TABLE IF NOT EXISTS workouts (
 workout_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 workout_date DATE NOT NULL, workout_type VARCHAR(50) NOT NULL, duration_min INTEGER NOT NULL, notes TEXT
);
CREATE TABLE IF NOT EXISTS exercise_entries (
 entry_id INTEGER PRIMARY KEY, workout_id INTEGER NOT NULL REFERENCES workouts(workout_id) ON DELETE CASCADE,
 exercise_name VARCHAR(100) NOT NULL, sets INTEGER, repetitions INTEGER, distance_km FLOAT, load_kg FLOAT
);
CREATE TABLE IF NOT EXISTS food_items (
 food_id INTEGER PRIMARY KEY, name VARCHAR(120) NOT NULL UNIQUE, calories_per_serving FLOAT NOT NULL,
 serving_description VARCHAR(80) NOT NULL DEFAULT '1 serving'
);
CREATE TABLE IF NOT EXISTS meals (
 meal_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 meal_date DATE NOT NULL, meal_type VARCHAR(20) NOT NULL
);
CREATE TABLE IF NOT EXISTS meal_items (
 meal_item_id INTEGER PRIMARY KEY, meal_id INTEGER NOT NULL REFERENCES meals(meal_id) ON DELETE CASCADE,
 food_id INTEGER NOT NULL REFERENCES food_items(food_id), quantity FLOAT NOT NULL, calculated_calories FLOAT NOT NULL,
 custom_food_name VARCHAR(120), custom_calories_per_serving FLOAT
);
CREATE TABLE IF NOT EXISTS weight_records (
 record_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 record_date DATE NOT NULL, weight_value FLOAT NOT NULL
);
CREATE TABLE IF NOT EXISTS workout_routines (
 routine_id INTEGER PRIMARY KEY, owner_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 title VARCHAR(100) NOT NULL, description TEXT, visibility VARCHAR(20) NOT NULL DEFAULT 'private'
);
CREATE TABLE IF NOT EXISTS routine_exercises (
 routine_ex_id INTEGER PRIMARY KEY, routine_id INTEGER NOT NULL REFERENCES workout_routines(routine_id) ON DELETE CASCADE,
 exercise_name VARCHAR(100) NOT NULL, sets INTEGER, repetitions INTEGER, order_no INTEGER NOT NULL DEFAULT 1, instructions TEXT
);
CREATE TABLE IF NOT EXISTS routine_shares (
 share_id INTEGER PRIMARY KEY, routine_id INTEGER NOT NULL REFERENCES workout_routines(routine_id) ON DELETE CASCADE,
 recipient_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE, shared_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CONSTRAINT uq_routine_recipient UNIQUE(routine_id,recipient_id)
);
CREATE INDEX IF NOT EXISTS ix_users_email ON users(email);
CREATE INDEX IF NOT EXISTS ix_fitness_goals_user_id ON fitness_goals(user_id);
CREATE INDEX IF NOT EXISTS ix_workouts_user_id ON workouts(user_id);
CREATE INDEX IF NOT EXISTS ix_workouts_workout_date ON workouts(workout_date);
CREATE INDEX IF NOT EXISTS ix_meals_user_id ON meals(user_id);
CREATE INDEX IF NOT EXISTS ix_meals_meal_date ON meals(meal_date);
CREATE INDEX IF NOT EXISTS ix_weight_records_user_id ON weight_records(user_id);
CREATE INDEX IF NOT EXISTS ix_weight_records_record_date ON weight_records(record_date);
CREATE INDEX IF NOT EXISTS ix_workout_routines_owner_id ON workout_routines(owner_id);

CREATE TABLE IF NOT EXISTS water_records (
 record_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 record_date DATE NOT NULL, amount_ml INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS ix_water_records_user_id ON water_records(user_id);
CREATE TABLE IF NOT EXISTS routine_favorites (
 user_id INTEGER NOT NULL REFERENCES users(user_id) ON DELETE CASCADE,
 routine_id INTEGER NOT NULL REFERENCES workout_routines(routine_id) ON DELETE CASCADE,
 PRIMARY KEY (user_id, routine_id)
);
