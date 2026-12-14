"""Recipe Box application factory.

Blueprints:
- ``recipe_box.auth``    -- registration, login, logout, current user
- ``recipe_box.recipes`` -- recipe CRUD

Each feature package is layered the same way:
``routes.py`` (HTTP) -> ``*_service.py`` (business logic) ->
``*_data.py`` (persistence).
"""

import os

from flask import Flask, jsonify

from config import CONFIGS, Config


def create_app(config_name=None, config_object=None):
    app = Flask(__name__)

    if config_object is not None:
        app.config.from_object(config_object)
    elif config_name is not None:
        app.config.from_object(CONFIGS[config_name])
    else:
        app.config.from_object(Config)

    os.makedirs(app.config["DATA_DIR"], exist_ok=True)

    from sqlalchemy import event
    from sqlalchemy.engine import Engine

    from recipe_box.models import db

    @event.listens_for(Engine, "connect")
    def _enable_sqlite_foreign_keys(dbapi_connection, _record):
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys=ON")
        except Exception:
            pass
        cursor.close()

    db.init_app(app)

    from recipe_box.extensions import cache, limiter

    app.config.setdefault("CACHE_TYPE", "SimpleCache")
    app.config.setdefault("CACHE_DEFAULT_TIMEOUT", 60)
    cache.init_app(app)
    limiter.init_app(app)

    from flask_migrate import Migrate

    Migrate(app, db)
    if not os.environ.get("SKIP_CREATE_ALL"):
        with app.app_context():
            db.create_all()

    from recipe_box.auth.routes import auth_bp
    from recipe_box.recipes.routes import recipes_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(recipes_bp, url_prefix="/recipes")

    @app.get("/")
    def index():
        return jsonify(
            name="Recipe Box",
            endpoints={
                "auth": ["/auth/register", "/auth/login", "/auth/logout", "/auth/me"],
                "recipes": ["/recipes", "/recipes/<id>"],
            },
        )

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    return app
