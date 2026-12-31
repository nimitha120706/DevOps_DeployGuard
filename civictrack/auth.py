"""Session login for DeployGuard dashboard (lab demo; credentials from environment)."""

import secrets
from functools import wraps

from flask import current_app, redirect, request, session, url_for


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("auth_user"):
            return view(*args, **kwargs)
        return redirect(url_for("civictrack.login", next=request.path))

    return wrapped


def credentials_valid(username: str, password: str) -> bool:
    expected_user = current_app.config["DEMO_LOGIN_USER"]
    expected_pass = current_app.config["DEMO_LOGIN_PASSWORD"]
    user_ok = secrets.compare_digest(username, expected_user)
    pass_ok = secrets.compare_digest(password, expected_pass)
    return user_ok and pass_ok