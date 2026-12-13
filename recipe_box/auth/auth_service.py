"""Business logic for authentication.

Routes call these functions; they never touch storage or hashing directly.
Each function returns ``(ok, result_or_error_message)``.
"""

from werkzeug.security import check_password_hash, generate_password_hash

from recipe_box.auth import auth_data

MIN_PASSWORD_LENGTH = 8


def register(username, password):
    username = (username or "").strip()
    if not username:
        return False, "username is required"
    if not password or len(password) < MIN_PASSWORD_LENGTH:
        return False, f"password must be at least {MIN_PASSWORD_LENGTH} characters"
    if auth_data.get_user(username) is not None:
        return False, "username already taken"
    created = auth_data.create_user(username, generate_password_hash(password))
    if not created:
        return False, "username already taken"
    return True, {"username": username}


def authenticate(username, password):
    user = auth_data.get_user((username or "").strip())
    if user is None or not check_password_hash(user["password_hash"], password or ""):
        return False, "invalid username or password"
    return True, {"username": user["username"]}
