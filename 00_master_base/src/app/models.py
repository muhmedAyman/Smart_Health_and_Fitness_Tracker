from datetime import date
from werkzeug.security import generate_password_hash, check_password_hash
from src.app import db


class User(db.Model):
    __tablename__ = "users"
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=True)
    height_cm = db.Column(db.Float, nullable=True)
    preferred_units = db.Column(db.String(20), default="metric")

    goals = db.relationship("FitnessGoal", backref="user", cascade="all, delete-orphan")
    workouts = db.relationship("Workout", backref="user", cascade="all, delete-orphan")
    weight_records = db.relationship("WeightRecord", backref="user", cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class FitnessGoal(db.Model):
    __tablename__ = "fitness_goals"
    goal_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    goal_type = db.Column(db.String(30), nullable=False)
    target_value = db.Column(db.Float, nullable=False)
    start_date = db.Column(db.Date, default=date.today)
    end_date = db.Column(db.Date, nullable=True)


class Workout(db.Model):
    __tablename__ = "workouts"
    workout_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    workout_date = db.Column(db.Date, nullable=False)
    workout_type = db.Column(db.String(50), nullable=False)
    duration_min = db.Column(db.Integer, nullable=False)
    notes = db.Column(db.Text, nullable=True)


class WeightRecord(db.Model):
    __tablename__ = "weight_records"
    record_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    record_date = db.Column(db.Date, nullable=False)
    weight_value = db.Column(db.Float, nullable=False)
