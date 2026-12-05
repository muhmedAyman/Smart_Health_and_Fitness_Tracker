"""PLACEHOLDER - replaced by Mohamed Ayman in feature/mohamed-auth.
Until then login_required lets everyone through and current_user() returns None."""
from functools import wraps


def current_user():
    return None


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        return view(*args, **kwargs)
    return wrapped
