"""HTTP layer for authentication (JSON API, session cookie)."""

from functools import wraps

from flask import Blueprint, jsonify, request, session

from recipe_box.auth import auth_service
from recipe_box.extensions import limiter

auth_bp = Blueprint("auth", __name__)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "username" not in session:
            return jsonify(error="login required"), 401
        return view(*args, **kwargs)

    return wrapped


@auth_bp.post("/register")
@limiter.limit("3 per minute")
def register():
    data = request.get_json(silent=True) or {}
    ok, result = auth_service.register(data.get("username"), data.get("password"))
    if not ok:
        return jsonify(error=result), 400
    session["username"] = result["username"]
    return jsonify(result), 201


@auth_bp.post("/login")
@limiter.limit("5 per minute")
def login():
    data = request.get_json(silent=True) or {}
    ok, result = auth_service.authenticate(data.get("username"), data.get("password"))
    if not ok:
        return jsonify(error=result), 401
    session["username"] = result["username"]
    return jsonify(result)


@auth_bp.post("/logout")
def logout():
    session.pop("username", None)
    return jsonify(status="logged out")


@auth_bp.get("/me")
@login_required
def me():
    return jsonify(username=session["username"])
