from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.app import db
from src.app.models import FitnessGoal, Workout, WeightRecord, Meal
from src.app.controllers.helpers import login_required, current_user, owned_or_404, finite_float

goals = Blueprint("goals", __name__)
VALID_GOALS = {"daily_calories", "weekly_workouts", "target_weight"}

@goals.route("/goals", methods=["GET", "POST"])
@login_required
def manage_goals():
    user = current_user()
    if request.method == "POST":
        try:
            kind = request.form.get("goal_type", "")
            value = finite_float(request.form.get("target_value", ""))
            end_raw = request.form.get("end_date", "").strip()
            end_date = date.fromisoformat(end_raw) if end_raw else None
            if kind not in VALID_GOALS or value <= 0 or (end_date and end_date < date.today()):
                raise ValueError
            if kind == "target_weight" and user.preferred_units == "imperial":
                value /= 2.20462
            if kind == "weekly_workouts" and value != int(value):
                raise ValueError
            goal = FitnessGoal.query.filter_by(user_id=user.user_id, goal_type=kind).first()
            if goal:
                goal.target_value, goal.start_date, goal.end_date = value, date.today(), end_date
            else:
                db.session.add(FitnessGoal(user_id=user.user_id, goal_type=kind, target_value=value, end_date=end_date))
            db.session.commit()
            flash("Goal saved.", "success")
            return redirect(url_for("goals.manage_goals"))
        except (ValueError, TypeError):
            flash("Choose a valid goal and enter a positive numeric target.", "error")
    items = FitnessGoal.query.filter_by(user_id=user.user_id).order_by(FitnessGoal.goal_type).all()
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    workouts = Workout.query.filter(Workout.user_id == user.user_id,
        Workout.workout_date >= week_start, Workout.workout_date <= today).count()
    weight = WeightRecord.query.filter(WeightRecord.user_id == user.user_id,
        WeightRecord.record_date <= today).order_by(WeightRecord.record_date.desc()).first()
    calories = sum(meal.total_calories for meal in Meal.query.filter_by(user_id=user.user_id, meal_date=today).all())
    progress = {"weekly_workouts": workouts, "target_weight": weight.weight_value if weight else None,
                "daily_calories": round(calories, 2)}
    targets = {}
    imperial = user.preferred_units == "imperial"
    for goal in items:
        targets[goal.goal_id] = goal.target_value
        if imperial and goal.goal_type == "target_weight":
            targets[goal.goal_id] = round(goal.target_value * 2.20462, 2)
    if imperial and progress["target_weight"] is not None:
        progress["target_weight"] = round(progress["target_weight"] * 2.20462, 2)
    return render_template("goals.html", goals=items, targets=targets, progress=progress, today=today, imperial=imperial)

@goals.post("/goals/<int:goal_id>/delete")
@login_required
def delete_goal(goal_id):
    goal = owned_or_404(FitnessGoal, "goal_id", goal_id, current_user().user_id)
    db.session.delete(goal)
    db.session.commit()
    flash("Goal deleted.", "success")
    return redirect(url_for("goals.manage_goals"))
