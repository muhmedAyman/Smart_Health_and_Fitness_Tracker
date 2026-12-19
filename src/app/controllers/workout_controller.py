from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from src.app import db
from src.app.models import Workout, ExerciseEntry
from src.app.controllers.helpers import login_required, current_user, owned_or_404, finite_float, bounded_int

workouts = Blueprint("workouts", __name__)

@workouts.get("/workouts")
@login_required
def history():
    user = current_user()
    query = Workout.query.filter_by(user_id=user.user_id)
    start, end = request.args.get("start"), request.args.get("end")
    kind = request.args.get("type", "").strip()
    try:
        if start: query = query.filter(Workout.workout_date >= date.fromisoformat(start))
        if end: query = query.filter(Workout.workout_date <= date.fromisoformat(end))
    except ValueError:
        flash("Invalid date filter.", "error")
    if kind: query = query.filter(Workout.workout_type.ilike(f"%{kind}%"))
    records = query.order_by(Workout.workout_date.desc()).all()
    return render_template("workouts.html", workouts=records)

@workouts.route("/workouts/add", methods=["GET", "POST"])
@workouts.route("/workouts/new", methods=["GET", "POST"])
@workouts.route("/workouts/<int:workout_id>/edit", methods=["GET", "POST"])
@login_required
def save_workout(workout_id=None):
    user = current_user()
    workout = owned_or_404(Workout, "workout_id", workout_id, user.user_id) if workout_id else None
    if request.method == "POST":
        try:
            when = date.fromisoformat(request.form.get("workout_date", ""))
            kind = request.form.get("workout_type", "").strip()
            duration = bounded_int(request.form.get("duration_min", "0"), 1, 1440)
            if not kind or len(kind) > 50: raise ValueError
            if not workout:
                workout = Workout(user_id=user.user_id)
                db.session.add(workout)
            workout.workout_date, workout.workout_type = when, kind
            workout.duration_min = duration
            workout.notes = request.form.get("notes", "").strip()
            db.session.commit()
            flash("Workout saved.", "success")
            return redirect(url_for("workouts.history"))
        except (ValueError, TypeError):
            flash("Enter a valid date, workout type, and positive duration.", "error")
    return render_template("workout_form.html", workout=workout, today=date.today().isoformat())

@workouts.post("/workouts/<int:workout_id>/delete")
@login_required
def delete_workout(workout_id):
    workout = owned_or_404(Workout, "workout_id", workout_id, current_user().user_id)
    db.session.delete(workout)
    db.session.commit()
    flash("Workout deleted.", "success")
    return redirect(url_for("workouts.history"))

@workouts.route("/workouts/<int:workout_id>/exercises", methods=["GET", "POST"])
@login_required
def exercises(workout_id):
    workout = owned_or_404(Workout, "workout_id", workout_id, current_user().user_id)
    if request.method == "POST":
        try:
            name = request.form.get("exercise_name", "").strip()
            sets_raw, reps_raw = request.form.get("sets", ""), request.form.get("repetitions", "")
            distance_raw, load_raw = request.form.get("distance_km", ""), request.form.get("load_kg", "")
            sets = bounded_int(sets_raw, 0, 10_000) if sets_raw else None
            reps = bounded_int(reps_raw, 0, 10_000) if reps_raw else None
            distance = finite_float(distance_raw, 100_000) if distance_raw else None
            load = finite_float(load_raw, 100_000) if load_raw else None
            if current_user().preferred_units == "imperial":
                distance = distance / 0.621371 if distance is not None else None
                load = load / 2.20462 if load is not None else None
            if not name or len(name) > 100 or any(x is not None and x < 0 for x in (sets, reps, distance, load)): raise ValueError
            db.session.add(ExerciseEntry(workout_id=workout.workout_id, exercise_name=name, sets=sets,
                                         repetitions=reps, distance_km=distance, load_kg=load))
            db.session.commit()
            flash("Exercise added.", "success")
            return redirect(url_for("workouts.exercises", workout_id=workout_id))
        except ValueError:
            flash("Enter a name and non-negative exercise details.", "error")
    return render_template("exercises.html", workout=workout, imperial=current_user().preferred_units == "imperial")

@workouts.post("/exercises/<int:entry_id>/delete")
@login_required
def delete_exercise(entry_id):
    entry = ExerciseEntry.query.join(Workout).filter(
        ExerciseEntry.entry_id == entry_id, Workout.user_id == current_user().user_id
    ).first_or_404()
    workout_id = entry.workout_id
    db.session.delete(entry)
    db.session.commit()
    return redirect(url_for("workouts.exercises", workout_id=workout_id))
