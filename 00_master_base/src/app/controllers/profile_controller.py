"""PLACEHOLDER - replaced by Yahia Ayman in their feature branch."""
from flask import Blueprint

profile = Blueprint("profile", __name__)


@profile.route("/profile", methods=["GET", "POST"])
def manage_profile():
    return "Profile page - coming soon (Yahia Ayman)"
