from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.app import db
from src.app.models import Workout
from src.app.controllers.helpers import login_required, current_user

workouts = Blueprint("workouts", __name__)



@workouts.route("/workouts")
def history():
    return "Workout history - coming soon (Mariam Abdelfarrag)"



@workouts.route("/workouts/add", methods=["GET", "POST"])
@workouts.route("/workouts/<int:workout_id>/edit", methods=["GET", "POST"])
def save_workout(workout_id=None):
    return "Add/Edit workout - coming soon (Jomana Ashraf)"


@workouts.route("/workouts/<int:workout_id>/delete", methods=["POST"])
def delete_workout(workout_id):
    return "Delete workout - coming soon (Jomana Ashraf)"
