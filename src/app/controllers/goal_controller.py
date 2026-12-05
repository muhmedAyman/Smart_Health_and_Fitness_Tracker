from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.app import db
from src.app.models import FitnessGoal
from src.app.controllers.helpers import login_required, current_user

goals = Blueprint("goals", __name__)


@goals.route("/goals", methods=["GET", "POST"])
@login_required
def manage_goals():
    user = current_user()
    if request.method == "POST":
        goal_type = request.form.get("goal_type", "")
        value = request.form.get("target_value", "")
        try:
            target = float(value)
            if goal_type not in ("daily_calories", "weekly_workouts", "target_weight") or target <= 0:
                raise ValueError
            goal = FitnessGoal.query.filter_by(user_id=user.user_id, goal_type=goal_type).first()
            if goal:
                goal.target_value = target
                goal.start_date = date.today()
            else:
                db.session.add(FitnessGoal(user_id=user.user_id, goal_type=goal_type, target_value=target))
            db.session.commit()
            flash("Fitness goal saved.", "success")
            return redirect(url_for("goals.manage_goals"))
        except ValueError:
            flash("Choose a goal type and enter a positive number.", "error")
    user_goals = FitnessGoal.query.filter_by(user_id=user.user_id).order_by(FitnessGoal.goal_type).all()
    return render_template("goals.html", goals=user_goals)
