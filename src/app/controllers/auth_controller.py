import hashlib, secrets, smtplib, os
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from email_validator import validate_email, EmailNotValidError
from sqlalchemy.exc import IntegrityError
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, current_app
from src.app import db
from src.app.models import User, PasswordResetToken
from src.app.controllers.helpers import current_user, login_required

auth = Blueprint("auth", __name__)


def _utcnow():
    # Naive UTC timestamp (matches the DateTime columns) without the deprecated utcnow().
    return datetime.now(timezone.utc).replace(tzinfo=None)


def _valid_email(email):
    try:
        validate_email(email, check_deliverability=False)
        return len(email) <= 255
    except EmailNotValidError:
        return False

def _send_reset_email(user, token):
    host = os.getenv("SMTP_HOST")
    if not host:
        if os.getenv("FLASK_ENV") != "production":
            current_app.logger.warning("Development password reset link: %s", url_for("auth.reset_password", token=token, _external=True))
        return
    msg = EmailMessage()
    msg["Subject"] = "Smart Health Tracker password reset"
    msg["From"] = os.getenv("SMTP_FROM", os.getenv("SMTP_USERNAME", "noreply@example.com"))
    msg["To"] = user.email
    msg.set_content(f"Use this one-time link to reset your password: {url_for('auth.reset_password', token=token, _external=True)}")
    with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "587")), timeout=10) as server:
        server.starttls()
        if os.getenv("SMTP_USERNAME"):
            server.login(os.getenv("SMTP_USERNAME"), os.getenv("SMTP_PASSWORD", ""))
        server.send_message(msg)

@auth.get("/")
def home():
    return redirect(url_for("auth.dashboard" if session.get("user_id") else "auth.login"))

@auth.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or len(name) > 100 or not _valid_email(email) or len(password) < 8:
            flash("Enter a name, valid email, and password of at least 8 characters.", "error")
        elif User.query.filter_by(email=email).first():
            flash("This email is already registered.", "error")
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash("This email is already registered.", "error")
                return render_template("register.html")
            flash("Account created. Please log in.", "success")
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

@auth.get("/logout")
def logout():
    session.clear()
    flash("You have logged out.", "success")
    return redirect(url_for("auth.login"))

@auth.get("/dashboard")
@login_required
def dashboard():
    user = current_user()
    return render_template("dashboard.html", user=user)

@auth.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user:
            token = secrets.token_urlsafe(32)
            record = PasswordResetToken(
                user_id=user.user_id,
                token_hash=hashlib.sha256(token.encode()).hexdigest(),
                expires_at=_utcnow() + timedelta(minutes=current_app.config["RESET_TOKEN_MINUTES"])
            )
            db.session.add(record)
            db.session.commit()
            try:
                _send_reset_email(user, token)
            except Exception:
                current_app.logger.exception("Could not send password reset email")
        flash("If the account exists, password recovery instructions have been sent.", "success")
        return redirect(url_for("auth.login"))
    return render_template("forgot_password.html")

@auth.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    record = PasswordResetToken.query.filter_by(token_hash=token_hash, used=False).first()
    if not record or record.expires_at < _utcnow():
        flash("This reset link is invalid or expired.", "error")
        return redirect(url_for("auth.forgot_password"))
    if request.method == "POST":
        password = request.form.get("password", "")
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
        else:
            user = db.session.get(User, record.user_id)
            user.set_password(password)
            # Invalidate every outstanding reset link for this account, not just the one used.
            PasswordResetToken.query.filter_by(user_id=user.user_id, used=False).update({"used": True})
            db.session.commit()
            flash("Password updated. Please log in.", "success")
            return redirect(url_for("auth.login"))
    return render_template("reset_password.html")
