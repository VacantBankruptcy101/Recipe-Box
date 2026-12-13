"""Business logic for authentication.

Routes call these functions; they never touch storage or hashing directly.
Each function returns ``(ok, result_or_error_message)``.
"""

from werkzeug.security import check_password_hash, generate_password_hash

from sqlalchemy.exc import IntegrityError

from recipe_box.models import User, db

MIN_PASSWORD_LENGTH = 8


def register(username, password):
    username = (username or "").strip()
    if not username:
        return False, "username is required"
    if not password or len(password) < MIN_PASSWORD_LENGTH:
        return False, f"password must be at least {MIN_PASSWORD_LENGTH} characters"
    if User.query.filter_by(username=username).first() is not None:
        return False, "username already taken"
    user = User(username=username, password_hash=generate_password_hash(password))
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return False, "username already taken"
    return True, {"username": username}


def authenticate(username, password):
    user = User.query.filter_by(username=(username or "").strip()).first()
    if user is None or not check_password_hash(user.password_hash, password or ""):
        return False, "invalid username or password"
    return True, {"username": user.username}
