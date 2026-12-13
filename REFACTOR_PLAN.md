# Refactor Plan: Monolith -> Layered Flask Package

## Goal

Move from a single-file Flask app to a package layout where each feature
(auth, recipes) is layered the same way, so features can grow, be tested,
and swap storage without touching unrelated code.

## Target layout

```
.
├── app.py                  # entry point, THIN: create_app() only
├── REFACTOR_PLAN.md        # this file
├── config.py               # Config classes, env-driven
├── recipe_box/             # Flask package
│   ├── __init__.py         # application factory: create_app()
│   ├── auth/
│   │   ├── __init__.py
│   │   ├── routes.py       # HTTP layer (blueprint)
│   │   ├── auth_service.py # business logic
│   │   └── auth_data.py    # persistence
│   └── recipes/
│       ├── __init__.py
│       ├── routes.py
│       ├── recipe_service.py
│       └── recipe_data.py
└── requirements.txt
```

Config lives at the repo root (`config.py`), not inside the package, so
deployment tooling can import it without importing the app.

## Layer rules

1. **routes.py** speaks HTTP only: parse the request, call one service
   function, translate the result into a status code + JSON. No validation
   rules, no storage access.
2. **`*_service.py`** owns business logic: validation, ownership checks,
   password hashing. Returns `(ok, result_or_error)`; never imports Flask
   request/session objects.
3. **`*_data.py`** owns persistence behind plain functions
   (`get_user`, `create_recipe`, ...). Current implementation is JSON files
   in `DATA_DIR`; swapping in SQLAlchemy later means rewriting only this
   layer.
4. Dependencies point one way: routes -> service -> data. Features may
   import another feature's routes helpers (e.g. `login_required`) but not
   its data layer.

## Migration steps

1. [x] Create the `recipe_box` package with the application factory.
2. [x] Move auth into `recipe_box/auth/` (blueprint, service, data).
3. [x] Move recipes into `recipe_box/recipes/` (blueprint, service, data).
4. [x] Extract configuration into root `config.py` (env-driven, with
       development/testing/production classes).
5. [x] Reduce `app.py` to a thin entry point (`app = create_app()`).
6. [x] Add tests covering auth flow and recipe CRUD + ownership.
7. [ ] Replace JSON-file persistence with a database (SQLAlchemy) behind
       the existing `*_data.py` interfaces.
8. [ ] Add HTML templates / frontend on top of the same service layer.
9. [ ] Add migrations, logging config, and a production WSGI setup
       (gunicorn) with `SECRET_KEY` required from the environment.

## Verification

- `python -m pytest` (or `python -m unittest discover -s tests`) passes.
- `flask --app app run` serves `/health` and the JSON API.
- Register -> login -> create recipe -> edit -> delete works end to end;
  a second user cannot edit or delete the first user's recipe.
