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
@login_required
def save_workout(workout_id=None):
    user = current_user()
    workout = Workout.query.filter_by(workout_id=workout_id, user_id=user.user_id).first() if workout_id else None
    if workout_id and not workout:
        flash("Workout not found.", "error")
        return redirect(url_for("workouts.history"))
    if request.method == "POST":
        try:
            workout_date = datetime.strptime(request.form.get("workout_date", ""), "%Y-%m-%d").date()
            workout_type = request.form.get("workout_type", "").strip()
            duration = int(request.form.get("duration_min", "0"))
            notes = request.form.get("notes", "").strip()
            if not workout_type or duration <= 0:
                raise ValueError
            if workout is None:
                workout = Workout(user_id=user.user_id)
                db.session.add(workout)
            workout.workout_date = workout_date
            workout.workout_type = workout_type
            workout.duration_min = duration
            workout.notes = notes
            db.session.commit()
            flash("Workout saved.", "success")
            return redirect(url_for("workouts.history"))
        except ValueError:
            flash("Enter a valid date, workout type, and positive duration.", "error")
    return render_template("workout_form.html", workout=workout)


@workouts.route("/workouts/<int:workout_id>/delete", methods=["POST"])
@login_required
def delete_workout(workout_id):
    user = current_user()
    workout = Workout.query.filter_by(workout_id=workout_id, user_id=user.user_id).first()
    if workout:
        db.session.delete(workout)
        db.session.commit()
        flash("Workout deleted.", "success")
    else:
        flash("Workout not found.", "error")
    return redirect(url_for("workouts.history"))