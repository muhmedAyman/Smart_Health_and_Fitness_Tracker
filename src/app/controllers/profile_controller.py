from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.app import db
from src.app.controllers.helpers import login_required, current_user

profile = Blueprint("profile", __name__)


@profile.route("/profile", methods=["GET", "POST"])
@login_required
def manage_profile():
    user = current_user()
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        height = request.form.get("height_cm", "").strip()
        dob = request.form.get("date_of_birth", "").strip()
        units = request.form.get("preferred_units", "metric")
        try:
            if not name:
                raise ValueError
            parsed_height = float(height) if height else None
            if parsed_height is not None and parsed_height <= 0:
                raise ValueError
            parsed_dob = datetime.strptime(dob, "%Y-%m-%d").date() if dob else None
            if units not in ("metric", "imperial"):
                raise ValueError
            user.name = name
            user.height_cm = parsed_height
            user.date_of_birth = parsed_dob
            user.preferred_units = units
            db.session.commit()
            flash("Profile updated.", "success")
            return redirect(url_for("profile.manage_profile"))
        except ValueError:
            flash("Please enter valid profile information.", "error")
    return render_template("profile.html", user=user)
