from datetime import date, timedelta
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from src.app import db
from src.app.models import WeightRecord, Workout, Meal, FitnessGoal
from src.app.controllers.helpers import login_required, current_user, finite_float, active_calorie_goal

progress = Blueprint("progress", __name__)

@progress.route("/weight", methods=["GET", "POST"])
@login_required
def weight_tracking():
    user = current_user()
    if request.method == "POST":
        try:
            when = date.fromisoformat(request.form.get("record_date", ""))
            value = finite_float(request.form.get("weight_value", "0"), 1600)
            if user.preferred_units == "imperial":
                value /= 2.20462
            if value > 700:
                raise ValueError
            if value <= 0: raise ValueError
            db.session.add(WeightRecord(user_id=user.user_id, record_date=when, weight_value=value))
            db.session.commit()
            flash("Weight record saved.", "success")
            return redirect(url_for("progress.weight_tracking"))
        except ValueError:
            flash("Enter a valid date and positive weight.", "error")
    records = WeightRecord.query.filter_by(user_id=user.user_id).order_by(WeightRecord.record_date.desc()).all()
    return render_template("weight.html", records=records, today=date.today().isoformat(), imperial=user.preferred_units == "imperial")

@progress.get("/progress")
@login_required
def progress_page():
    return render_template("progress.html", start=(date.today()-timedelta(days=30)).isoformat(), end=date.today().isoformat())

@progress.get("/api/progress/<kind>")
@login_required
def chart_data(kind):
    user_id = current_user().user_id
    try:
        end = date.fromisoformat(request.args.get("end") or date.today().isoformat())
        start = date.fromisoformat(request.args.get("start") or (end-timedelta(days=30)).isoformat())
        if start > end:
            raise ValueError
    except ValueError:
        return jsonify({"error": "Invalid date range"}), 400
    if kind == "weight":
        rows = WeightRecord.query.filter(WeightRecord.user_id == user_id, WeightRecord.record_date >= start, WeightRecord.record_date <= end).order_by(WeightRecord.record_date).all()
        imperial = current_user().preferred_units == "imperial"
        data = [{"date": r.record_date.isoformat(), "value": round(r.weight_value * 2.20462, 2) if imperial else r.weight_value} for r in rows]
        return jsonify({"kind": kind, "start": start.isoformat(), "end": end.isoformat(), "unit": "lb" if imperial else "kg", "data": data})
    elif kind == "workouts":
        rows = Workout.query.filter(Workout.user_id == user_id, Workout.workout_date >= start, Workout.workout_date <= end).order_by(Workout.workout_date).all()
        grouped = {}
        for row in rows:
            week_start = row.workout_date.fromordinal(row.workout_date.toordinal() - row.workout_date.weekday())
            key = week_start.isoformat()
            grouped[key] = grouped.get(key, 0) + 1
        data = [{"date": k, "value": v} for k, v in sorted(grouped.items())]
    elif kind == "calories":
        rows = Meal.query.filter(Meal.user_id == user_id, Meal.meal_date >= start, Meal.meal_date <= end).order_by(Meal.meal_date).all()
        grouped = {}
        for row in rows: grouped[row.meal_date.isoformat()] = grouped.get(row.meal_date.isoformat(), 0) + row.total_calories
        data = [{"date": k, "value": round(v, 2)} for k, v in sorted(grouped.items())]
        goal = active_calorie_goal(user_id, end)
        target = goal.target_value if goal else None
        return jsonify({"kind": kind, "start": start.isoformat(), "end": end.isoformat(), "target": target, "data": data})
    else:
        return jsonify({"error": "Unknown chart type"}), 404
    return jsonify({"kind": kind, "start": start.isoformat(), "end": end.isoformat(), "data": data})
