from datetime import date, datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from src.app import db


def _utcnow():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(db.Model):
    __tablename__ = "users"
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=True)
    height_cm = db.Column(db.Float, nullable=True)
    preferred_units = db.Column(db.String(20), nullable=False, default="metric")
    goals = db.relationship("FitnessGoal", backref="user", cascade="all, delete-orphan")
    workouts = db.relationship("Workout", backref="user", cascade="all, delete-orphan")
    meals = db.relationship("Meal", backref="user", cascade="all, delete-orphan")
    weight_records = db.relationship("WeightRecord", backref="user", cascade="all, delete-orphan")
    routines = db.relationship("WorkoutRoutine", backref="owner", cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class PasswordResetToken(db.Model):
    __tablename__ = "password_reset_tokens"
    token_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    token_hash = db.Column(db.String(255), nullable=False, unique=True)
    expires_at = db.Column(db.DateTime, nullable=False)
    used = db.Column(db.Boolean, nullable=False, default=False)

class FitnessGoal(db.Model):
    __tablename__ = "fitness_goals"
    goal_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    goal_type = db.Column(db.String(30), nullable=False)
    target_value = db.Column(db.Float, nullable=False)
    start_date = db.Column(db.Date, nullable=False, default=date.today)
    end_date = db.Column(db.Date, nullable=True)

class Workout(db.Model):
    __tablename__ = "workouts"
    workout_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    workout_date = db.Column(db.Date, nullable=False, index=True)
    workout_type = db.Column(db.String(50), nullable=False)
    duration_min = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text)
    exercises = db.relationship("ExerciseEntry", backref="workout", cascade="all, delete-orphan")

class ExerciseEntry(db.Model):
    __tablename__ = "exercise_entries"
    entry_id = db.Column(db.Integer, primary_key=True)
    workout_id = db.Column(db.Integer, db.ForeignKey("workouts.workout_id", ondelete="CASCADE"), nullable=False)
    exercise_name = db.Column(db.String(100), nullable=False)
    sets = db.Column(db.Integer)
    repetitions = db.Column(db.Integer)
    distance_km = db.Column(db.Float)
    load_kg = db.Column(db.Float)

class FoodItem(db.Model):
    __tablename__ = "food_items"
    food_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False, unique=True)
    calories_per_serving = db.Column(db.Float, nullable=False)
    serving_description = db.Column(db.String(80), nullable=False, default="1 serving")
    meal_items = db.relationship("MealItem", backref="food", cascade="all, delete-orphan")

class Meal(db.Model):
    __tablename__ = "meals"
    meal_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    meal_date = db.Column(db.Date, nullable=False, index=True)
    meal_type = db.Column(db.String(20), nullable=False)
    items = db.relationship("MealItem", backref="meal", cascade="all, delete-orphan")

    @property
    def total_calories(self):
        return round(sum(item.calculated_calories for item in self.items), 2)

class MealItem(db.Model):
    __tablename__ = "meal_items"
    meal_item_id = db.Column(db.Integer, primary_key=True)
    meal_id = db.Column(db.Integer, db.ForeignKey("meals.meal_id", ondelete="CASCADE"), nullable=False)
    food_id = db.Column(db.Integer, db.ForeignKey("food_items.food_id"), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    calculated_calories = db.Column(db.Float, nullable=False)
    custom_food_name = db.Column(db.String(120))
    custom_calories_per_serving = db.Column(db.Float)

    @property
    def display_name(self):
        return self.custom_food_name or self.food.name

    @property
    def unit_calories(self):
        if self.custom_calories_per_serving is not None:
            return self.custom_calories_per_serving
        return self.food.calories_per_serving

class WeightRecord(db.Model):
    __tablename__ = "weight_records"
    record_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    record_date = db.Column(db.Date, nullable=False, index=True)
    weight_value = db.Column(db.Float, nullable=False)

class WorkoutRoutine(db.Model):
    __tablename__ = "workout_routines"
    routine_id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    visibility = db.Column(db.String(20), nullable=False, default="private")
    exercises = db.relationship("RoutineExercise", backref="routine", cascade="all, delete-orphan")
    shares = db.relationship("RoutineShare", backref="routine", cascade="all, delete-orphan")

    def can_view(self, viewer_id):
        return self.visibility == "public" or self.owner_id == viewer_id or (self.visibility == "shared" and any(s.recipient_id == viewer_id for s in self.shares))

class RoutineExercise(db.Model):
    __tablename__ = "routine_exercises"
    routine_ex_id = db.Column(db.Integer, primary_key=True)
    routine_id = db.Column(db.Integer, db.ForeignKey("workout_routines.routine_id", ondelete="CASCADE"), nullable=False)
    exercise_name = db.Column(db.String(100), nullable=False)
    sets = db.Column(db.Integer)
    repetitions = db.Column(db.Integer)
    order_no = db.Column(db.Integer, nullable=False, default=1)
    instructions = db.Column(db.Text)

class RoutineShare(db.Model):
    __tablename__ = "routine_shares"
    share_id = db.Column(db.Integer, primary_key=True)
    routine_id = db.Column(db.Integer, db.ForeignKey("workout_routines.routine_id", ondelete="CASCADE"), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    shared_at = db.Column(db.DateTime, nullable=False, default=_utcnow)
    __table_args__ = (db.UniqueConstraint("routine_id", "recipient_id", name="uq_routine_recipient"),)


class WaterRecord(db.Model):
    __tablename__ = "water_records"
    record_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False, index=True)
    record_date = db.Column(db.Date, nullable=False)
    amount_ml = db.Column(db.Integer, nullable=False)


class RoutineFavorite(db.Model):
    __tablename__ = "routine_favorites"
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id", ondelete="CASCADE"), primary_key=True)
    routine_id = db.Column(db.Integer, db.ForeignKey("workout_routines.routine_id", ondelete="CASCADE"), primary_key=True)
    routine = db.relationship("WorkoutRoutine")
