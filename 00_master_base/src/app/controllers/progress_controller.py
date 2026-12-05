"""PLACEHOLDER - replaced by Mariam Abdelfarrag in their feature branch."""
from flask import Blueprint

progress = Blueprint("progress", __name__)


@progress.route("/weight", methods=["GET", "POST"])
def weight_tracking():
    return "Weight tracking page - coming soon (Mariam Abdelfarrag)"
