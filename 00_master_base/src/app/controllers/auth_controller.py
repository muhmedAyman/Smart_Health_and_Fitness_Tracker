"""PLACEHOLDER - replaced by Mohamed Ayman (FR-01, FR-02, FR-03) in feature/mohamed-auth."""
from flask import Blueprint

auth = Blueprint("auth", __name__)


@auth.route("/")
def home():
    return "Home - coming soon (Mohamed Ayman)"


@auth.route("/register", methods=["GET", "POST"])
def register():
    return "Register - coming soon (Mohamed Ayman)"


@auth.route("/login", methods=["GET", "POST"])
def login():
    return "Login - coming soon (Mohamed Ayman)"


@auth.route("/logout")
def logout():
    return "Logout - coming soon (Mohamed Ayman)"


@auth.route("/dashboard")
def dashboard():
    return "Dashboard - coming soon (Mohamed Ayman)"
