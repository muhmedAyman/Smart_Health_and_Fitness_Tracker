"""All query and transaction operations live here, not in route handlers."""
from src.app import db
from src.app.models import (User, PasswordResetToken, FitnessGoal, Meal, MealItem,
                            FoodItem, WeightRecord, Workout, ExerciseEntry,
                            WorkoutRoutine, RoutineShare)


def add(record):
    db.session.add(record)


def save():
    db.session.commit()


def delete(record):
    db.session.delete(record)


def rollback():
    db.session.rollback()


def flush():
    db.session.flush()


def get(model, key):
    return db.session.get(model, key)


def owned(model, id_field, key, user_id, owner_field="user_id"):
    return model.query.filter(getattr(model, id_field) == key,
                              getattr(model, owner_field) == user_id).first()


def user_by_email(email):
    return User.query.filter_by(email=email).first()


def reset_token(token_hash):
    return PasswordResetToken.query.filter_by(token_hash=token_hash, used=False).first()


def invalidate_tokens(user_id):
    PasswordResetToken.query.filter_by(user_id=user_id, used=False).update({"used": True})


def goal_for(user_id, kind):
    return FitnessGoal.query.filter_by(user_id=user_id, goal_type=kind).first()


def goals_for(user_id):
    return FitnessGoal.query.filter_by(user_id=user_id).order_by(FitnessGoal.goal_type).all()


def workouts_between(user_id, start, end):
    return Workout.query.filter(Workout.user_id == user_id, Workout.workout_date >= start,
                                Workout.workout_date <= end).order_by(Workout.workout_date).all()


def latest_weight(user_id, day):
    return WeightRecord.query.filter(WeightRecord.user_id == user_id,
        WeightRecord.record_date <= day).order_by(WeightRecord.record_date.desc()).first()


def foods(excluded_name):
    return FoodItem.query.filter(FoodItem.name != excluded_name).order_by(FoodItem.name).all()


def food_by_name(name):
    return FoodItem.query.filter_by(name=name).first()


def meals_for(user_id, kind="", search=""):
    query = Meal.query.filter_by(user_id=user_id)
    if kind:
        query = query.filter_by(meal_type=kind)
    if search:
        query = query.join(MealItem).join(FoodItem).filter(
            db.or_(MealItem.custom_food_name.contains(search, autoescape=True),
                   db.and_(MealItem.custom_food_name.is_(None), FoodItem.name.contains(search, autoescape=True))))
    return query.order_by(Meal.meal_date.desc()).all()


def meals_on(user_id, day):
    return Meal.query.filter_by(user_id=user_id, meal_date=day).all()


def meal_item_for(item_id, user_id):
    return MealItem.query.join(Meal).filter(MealItem.meal_item_id == item_id,
        Meal.user_id == user_id).first_or_404()


def weights_for(user_id):
    return WeightRecord.query.filter_by(user_id=user_id).order_by(WeightRecord.record_date.desc()).all()


def weights_between(user_id, start, end):
    return WeightRecord.query.filter(WeightRecord.user_id == user_id,
        WeightRecord.record_date >= start, WeightRecord.record_date <= end).order_by(WeightRecord.record_date).all()


def meals_between(user_id, start, end):
    return Meal.query.filter(Meal.user_id == user_id, Meal.meal_date >= start,
        Meal.meal_date <= end).order_by(Meal.meal_date).all()


def routines_for(user_id):
    return WorkoutRoutine.query.filter_by(owner_id=user_id).order_by(WorkoutRoutine.routine_id.desc()).all()


def visible_routines(user_id):
    shared = WorkoutRoutine.query.filter_by(visibility="public").all()
    shared += [s.routine for s in RoutineShare.query.filter_by(recipient_id=user_id).all()
               if s.routine.visibility != "private"]
    return list({r.routine_id: r for r in shared if r.owner_id != user_id}.values())


def routine_share(routine_id, recipient_id):
    return RoutineShare.query.filter_by(routine_id=routine_id, recipient_id=recipient_id).first()


def clear_shares(routine_id):
    RoutineShare.query.filter_by(routine_id=routine_id).delete()


def workout_history(user_id, start=None, end=None, kind=""):
    query = Workout.query.filter_by(user_id=user_id)
    if start:
        query = query.filter(Workout.workout_date >= start)
    if end:
        query = query.filter(Workout.workout_date <= end)
    if kind:
        query = query.filter(Workout.workout_type.ilike(f"%{kind}%"))
    return query.order_by(Workout.workout_date.desc()).all()


def exercise_for(entry_id, user_id):
    return ExerciseEntry.query.join(Workout).filter(
        ExerciseEntry.entry_id == entry_id, Workout.user_id == user_id).first_or_404()


def water_for(user_id, day=None):
    from src.app.models import WaterRecord
    query = WaterRecord.query.filter_by(user_id=user_id)
    if day is not None:
        query = query.filter_by(record_date=day)
    return query.order_by(WaterRecord.record_date.desc(), WaterRecord.record_id.desc()).all()


def favorite_for(user_id, routine_id):
    from src.app.models import RoutineFavorite
    return RoutineFavorite.query.filter_by(user_id=user_id, routine_id=routine_id).first()


def favorites_for(user_id):
    from src.app.models import RoutineFavorite
    return [record.routine for record in RoutineFavorite.query.filter_by(user_id=user_id).all()
            if record.routine.can_view(user_id)]
