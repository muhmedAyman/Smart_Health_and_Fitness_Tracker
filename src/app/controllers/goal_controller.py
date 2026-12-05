
from flask import Blueprint

goals = Blueprint("goals", __name__)


@goals.route("/goals", methods=["GET", "POST"])
def manage_goals():
    return "Goals page - coming soon (Yahia Ayman)"
