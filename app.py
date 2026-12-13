"""Thin entry point.

All application logic lives in the ``recipe_box`` package; this module only
creates the app via the application factory so WSGI servers (gunicorn,
uWSGI, mod_wsgi) and the Flask CLI can import it as ``app:app``.
"""

from recipe_box import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
