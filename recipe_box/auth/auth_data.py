"""Persistence layer for users.

Deliberately tiny: a JSON file in the app's DATA_DIR. Swap this module for
a real database (SQLAlchemy, etc.) without touching the service or routes,
as long as the function signatures stay the same.
"""

import json
import os
import threading

from flask import current_app

_lock = threading.Lock()


def _path():
    return os.path.join(current_app.config["DATA_DIR"], "users.json")


def _load():
    path = _path()
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _save(users):
    path = _path()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(users, fh, indent=2)
    os.replace(tmp, path)


def get_user(username):
    """Return the stored user record for ``username`` or None."""
    with _lock:
        return _load().get(username)


def create_user(username, password_hash):
    """Store a new user. Returns False if the username already exists."""
    with _lock:
        users = _load()
        if username in users:
            return False
        users[username] = {"username": username, "password_hash": password_hash}
        _save(users)
        return True
