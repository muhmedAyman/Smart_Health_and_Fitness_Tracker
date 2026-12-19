import csv
import io
from datetime import date
from flask import Blueprint, Response, abort, flash, redirect, render_template, request, url_for
from src.app.controllers.helpers import login_required, current_user, owned_or_404, bounded_int
from src.app.models import Meal, WaterRecord, WorkoutRoutine, RoutineFavorite
from src.app.repositories import data as repo

bonus = Blueprint("bonus", __name__)


@bonus.route("/meals/<int:meal_id>/edit", methods=["GET", "POST"])
@login_required
def edit_meal(meal_id):
    meal = owned_or_404(Meal, "meal_id", meal_id, current_user().user_id)
    if request.method == "POST":
        try:
            when = date.fromisoformat(request.form.get("meal_date", ""))
            kind = request.form.get("meal_type", "")
            if kind not in ("breakfast", "lunch", "dinner", "snack"):
                raise ValueError
            meal.meal_date, meal.meal_type = when, kind
            repo.save()
            flash("Meal details updated.", "success")
            return redirect(url_for("meals.meal_list"))
        except ValueError:
            flash("Choose a valid date and category.", "error")
    return render_template("edit_meal.html", meal=meal)


@bonus.route("/water", methods=["GET", "POST"])
@login_required
def water():
    user_id = current_user().user_id
    if request.method == "POST":
        try:
            when = date.fromisoformat(request.form.get("record_date", ""))
            amount = bounded_int(request.form.get("amount_ml", ""), 1, 100000)
            repo.add(WaterRecord(user_id=user_id, record_date=when, amount_ml=amount))
            repo.save()
            flash("Water record saved.", "success")
            return redirect(url_for("bonus.water", date=when.isoformat()))
        except (ValueError, TypeError):
            flash("Enter a valid date and positive amount.", "error")
    try:
        selected = date.fromisoformat(request.args.get("date", date.today().isoformat()))
    except ValueError:
        selected = date.today()
        flash("Invalid date; showing today.", "error")
    records = repo.water_for(user_id, selected)
    return render_template("water.html", selected=selected, records=records,
                           total=sum(r.amount_ml for r in records))


@bonus.post("/water/<int:record_id>/delete")
@login_required
def delete_water(record_id):
    record = owned_or_404(WaterRecord, "record_id", record_id, current_user().user_id)
    selected = record.record_date.isoformat()
    repo.delete(record)
    repo.save()
    return redirect(url_for("bonus.water", date=selected))


@bonus.get("/favorites")
@login_required
def favorites():
    return render_template("favorites.html", routines=repo.favorites_for(current_user().user_id))


@bonus.post("/routines/<int:routine_id>/favorite")
@login_required
def toggle_favorite(routine_id):
    user_id = current_user().user_id
    routine = repo.get(WorkoutRoutine, routine_id)
    if routine is None:
        abort(404)
    record = repo.favorite_for(user_id, routine_id)
    if record:
        repo.delete(record)
    elif not routine.can_view(user_id):
        abort(403)
    else:
        repo.add(RoutineFavorite(user_id=user_id, routine_id=routine_id))
    repo.save()
    return redirect(url_for("bonus.favorites"))


def csv_text(value):
    # Treat user-entered text as text, not spreadsheet formulas.
    value = str(value)
    if value.lstrip().startswith(("=", "+", "-", "@")) or value.startswith(("\t", "\r", "\n")):
        return "'" + value
    return value


@bonus.get("/export")
@login_required
def export_records():
    user_id = current_user().user_id
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["record_type", "date", "description", "value", "unit"])
    for meal in repo.meals_for(user_id):
        writer.writerow(["meal", meal.meal_date, meal.meal_type, meal.total_calories, "kcal"])
    for workout in repo.workout_history(user_id):
        writer.writerow(["workout", workout.workout_date, csv_text(workout.workout_type), workout.duration_min, "min"])
    for record in repo.weights_for(user_id):
        writer.writerow(["weight", record.record_date, "", record.weight_value, "kg"])
    for record in repo.water_for(user_id):
        writer.writerow(["water", record.record_date, "", record.amount_ml, "ml"])
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=personal_records.csv",
                             "Cache-Control": "no-store"})
