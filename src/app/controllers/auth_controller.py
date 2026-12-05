from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.app import db
from src.app.models import User

auth = Blueprint("auth", __name__)


@auth.route("/")
def home():
    if session.get("user_id"):
        return redirect(url_for("auth.dashboard"))
    return redirect(url_for("auth.login"))


@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or not password:
            flash("Please fill in all required fields.", "error")
        elif User.query.filter_by(email=email).first():
            flash("This email is already registered.", "error")
        elif len(password) < 6:
            flash("Password must contain at least 6 characters.", "error")
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            flash("Account created. You can now log in.", "success")
            return redirect(url_for("auth.login"))
    return render_template("register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session.clear()
            session["user_id"] = user.user_id
            return redirect(url_for("auth.dashboard"))
        flash("Invalid email or password.", "error")
    return render_template("login.html")


@auth.route("/logout")
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("auth.login"))


@auth.route("/dashboard")
def dashboard():
    from src.app.controllers.helpers import current_user
    user = current_user()
    if not user:
        return redirect(url_for("auth.login"))
    return render_template("dashboard.html", user=user)
