from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.app import db
from src.app.models import WeightRecord
from src.app.controllers.helpers import login_required, current_user

progress = Blueprint("progress", __name__)


@progress.route("/weight", methods=["GET", "POST"])
@login_required
def weight_tracking():
    user = current_user()
    if request.method == "POST":
        try:
            record_date = datetime.strptime(request.form.get("record_date", ""), "%Y-%m-%d").date()
            weight = float(request.form.get("weight_value", "0"))
            if weight <= 0:
                raise ValueError
            db.session.add(WeightRecord(user_id=user.user_id, record_date=record_date, weight_value=weight))
            db.session.commit()
            flash("Weight record saved.", "success")
            return redirect(url_for("progress.weight_tracking"))
        except ValueError:
            flash("Enter a valid date and a positive weight.", "error")
    records = WeightRecord.query.filter_by(user_id=user.user_id).order_by(WeightRecord.record_date.desc()).all()
    return render_template("weight.html", records=records)
