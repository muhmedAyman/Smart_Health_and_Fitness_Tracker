from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from src.app.repositories import data as repo
from src.app.models import WorkoutRoutine, RoutineExercise, RoutineShare, User
from src.app.controllers.helpers import login_required, current_user, owned_or_404, bounded_int

routines = Blueprint("routines", __name__)

@routines.route("/routines", methods=["GET", "POST"])
@login_required
def routine_list():
    user = current_user()
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        visibility = request.form.get("visibility", "private")
        if not title or len(title) > 100 or visibility not in ("private", "shared", "public"):
            flash("Enter a title and valid visibility.", "error")
        else:
            routine = WorkoutRoutine(owner_id=user.user_id, title=title, description=description, visibility=visibility)
            repo.add(routine)
            repo.save()
            flash("Routine created.", "success")
            return redirect(url_for("routines.routine_detail", routine_id=routine.routine_id))
    mine = repo.routines_for(user.user_id)
    shared = repo.visible_routines(user.user_id)
    return render_template("routines.html", routines=mine, shared=shared)

@routines.route("/routines/<int:routine_id>", methods=["GET", "POST"])
@login_required
def routine_detail(routine_id):
    routine = repo.get(WorkoutRoutine, routine_id)
    if routine is None:
        abort(404)
    user = current_user()
    if not routine.can_view(user.user_id):
        abort(403)
    if request.method == "POST":
        if routine.owner_id != user.user_id:
            abort(403)
        name = request.form.get("exercise_name", "").strip()
        try:
            sets = bounded_int(request.form.get("sets") or "0", 0, 10_000) or None
            reps = bounded_int(request.form.get("repetitions") or "0", 0, 10_000) or None
            order = bounded_int(request.form.get("order_no") or "1", 1, 1000)
            if not name or len(name) > 100: raise ValueError
            repo.add(RoutineExercise(routine_id=routine.routine_id, exercise_name=name, sets=sets,
                                           repetitions=reps, order_no=order, instructions=request.form.get("instructions", "")))
            repo.save()
            return redirect(url_for("routines.routine_detail", routine_id=routine_id))
        except ValueError:
            flash("Enter valid exercise details.", "error")
    return render_template("routine_detail.html", routine=routine, can_edit=routine.owner_id == user.user_id, favorite=repo.favorite_for(user.user_id, routine_id) is not None)

@routines.post("/routines/<int:routine_id>/share")
@login_required
def share_routine(routine_id):
    routine = owned_or_404(WorkoutRoutine, "routine_id", routine_id, current_user().user_id, owner_field="owner_id")
    email = request.form.get("email", "").strip().lower()
    recipient = repo.user_by_email(email) if email else None
    if not recipient:
        flash("Enter the email of an existing user.", "error")
    elif recipient.user_id == current_user().user_id:
        flash("You cannot share a routine with yourself.", "error")
    else:
        existing = repo.routine_share(routine_id, recipient.user_id)
        if not existing:
            repo.add(RoutineShare(routine_id=routine_id, recipient_id=recipient.user_id))
        if routine.visibility == "private":
            routine.visibility = "shared"
        repo.save()
        flash("Routine shared.", "success")
    return redirect(url_for("routines.routine_detail", routine_id=routine_id))


@routines.post("/routines/<int:routine_id>/visibility")
@login_required
def change_visibility(routine_id):
    routine = owned_or_404(WorkoutRoutine, "routine_id", routine_id, current_user().user_id, owner_field="owner_id")
    visibility = request.form.get("visibility", "")
    if visibility not in ("private", "shared", "public"):
        flash("Choose a valid visibility.", "error")
    else:
        routine.visibility = visibility
        if visibility == "private":
            repo.clear_shares(routine_id)
        repo.save()
        flash("Visibility updated.", "success")
    return redirect(url_for("routines.routine_detail", routine_id=routine_id))
