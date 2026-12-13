"""Configuration for Recipe Box.

Values are read from environment variables with development-safe defaults.
Override by setting the environment variables or by passing a config object
to ``recipe_box.create_app()``.
"""

import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-change-me")
    # Where the JSON data files live. Defaults to <repo>/instance/.
    DATA_DIR = os.environ.get(
        "RECIPE_BOX_DATA_DIR",
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance"),
    )


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = "testing"
    DATA_DIR = os.environ.get("RECIPE_BOX_TEST_DATA_DIR", "/tmp/recipe-box-test")


class ProductionConfig(Config):
    DEBUG = False


CONFIGS = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
