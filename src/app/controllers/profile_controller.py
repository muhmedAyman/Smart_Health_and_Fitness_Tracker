from datetime import datetime, date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.app.repositories import data as repo
from src.app.controllers.helpers import login_required, current_user, finite_float

profile = Blueprint("profile", __name__)

@profile.route("/profile", methods=["GET", "POST"])
@login_required
def manage_profile():
    user = current_user()
    if request.method == "POST":
        try:
            name = request.form.get("name", "").strip()
            height_raw = request.form.get("height_cm", "").strip()
            dob_raw = request.form.get("date_of_birth", "").strip()
            units = request.form.get("preferred_units", "metric")
            height = finite_float(height_raw, 300) if height_raw else None
            if height is not None and user.preferred_units == "imperial":
                height *= 2.54
            dob = datetime.strptime(dob_raw, "%Y-%m-%d").date() if dob_raw else None
            if not name or (height is not None and not 0 < height <= 300) or units not in ("metric", "imperial") or (dob and dob > date.today()):
                raise ValueError
            if len(name) > 100: raise ValueError
            user.name, user.height_cm, user.date_of_birth, user.preferred_units = name, height, dob, units
            repo.save()
            flash("Profile updated.", "success")
            return redirect(url_for("profile.manage_profile"))
        except ValueError:
            flash("Please enter valid profile information.", "error")
    height = user.height_cm
    height_unit = "cm"
    if user.preferred_units == "imperial":
        height_unit = "in"
        if height is not None:
            height = round(height / 2.54, 2)
    return render_template("profile.html", user=user, height=height, height_unit=height_unit)
