import math
from functools import wraps
from flask import session, redirect, url_for, abort
from src.app import db
from src.app.models import User


def db_user(user_id):
    return db.session.get(User, user_id)


def current_user():
    user_id = session.get("user_id")
    return db_user(user_id) if user_id else None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        user_id = session.get("user_id")
        # A stale session (e.g. the account no longer exists) must not reach the views.
        if not user_id or db_user(user_id) is None:
            session.clear()
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def owned_or_404(model, id_field, object_id, user_id, owner_field="user_id"):
    record = model.query.filter(getattr(model, id_field) == object_id,
                                getattr(model, owner_field) == user_id).first()
    if record is None:
        abort(404)
    return record


def finite_float(raw, maximum=1_000_000):
    """Parse a float, rejecting NaN/Infinity and absurdly large values."""
    value = float(raw)
    if not math.isfinite(value) or abs(value) > maximum:
        raise ValueError("number out of range")
    return value


def bounded_int(raw, minimum=0, maximum=100_000):
    """Parse an int and make sure it fits sensible (and SQLite-safe) bounds."""
    value = int(raw)
    if value < minimum or value > maximum:
        raise ValueError("integer out of range")
    return value


def active_calorie_goal(user_id, day):
    from src.app.models import FitnessGoal
    goal = FitnessGoal.query.filter_by(user_id=user_id, goal_type="daily_calories").first()
    if goal and (not goal.start_date or goal.start_date <= day) and (not goal.end_date or goal.end_date >= day):
        return goal
    return None
