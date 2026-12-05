from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.app import db
from src.app.models import Workout
from src.app.controllers.helpers import login_required, current_user

workouts = Blueprint("workouts", __name__)


# ============================================================
# SECTION 1 - FR-10 Workout history        (owner: Mariam Abdelfarrag)
# ============================================================
@workouts.route("/workouts")
@login_required
def history():
    user = current_user()
    records = Workout.query.filter_by(user_id=user.user_id).order_by(Workout.workout_date.desc()).all()
    return render_template("workouts.html", workouts=records)


# ============================================================
# SECTION 2 - FR-07/08/09 Add, edit, delete (owner: Jomana Ashraf)
# ============================================================
@workouts.route("/workouts/add", methods=["GET", "POST"])
@workouts.route("/workouts/<int:workout_id>/edit", methods=["GET", "POST"])
def save_workout(workout_id=None):
    return "Add/Edit workout - coming soon (Jomana Ashraf)"


@workouts.route("/workouts/<int:workout_id>/delete", methods=["POST"])
def delete_workout(workout_id):
    return "Delete workout - coming soon (Jomana Ashraf)"
