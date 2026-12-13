"""Persistence layer for recipes (JSON file in DATA_DIR).

Same contract as ``auth_data``: swap the storage engine here without
touching the service or routes.
"""

import json
import os
import threading
import uuid

from flask import current_app

_lock = threading.Lock()


def _path():
    return os.path.join(current_app.config["DATA_DIR"], "recipes.json")


def _load():
    path = _path()
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _save(recipes):
    path = _path()
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(recipes, fh, indent=2)
    os.replace(tmp, path)


def list_recipes(owner=None):
    with _lock:
        recipes = list(_load().values())
    if owner is not None:
        recipes = [r for r in recipes if r["owner"] == owner]
    return sorted(recipes, key=lambda r: r["title"].lower())


def get_recipe(recipe_id):
    with _lock:
        return _load().get(recipe_id)


def create_recipe(fields):
    recipe = {"id": uuid.uuid4().hex, **fields}
    with _lock:
        recipes = _load()
        recipes[recipe["id"]] = recipe
        _save(recipes)
    return recipe


def update_recipe(recipe_id, fields):
    with _lock:
        recipes = _load()
        if recipe_id not in recipes:
            return None
        recipes[recipe_id].update(fields)
        _save(recipes)
        return recipes[recipe_id]


def delete_recipe(recipe_id):
    with _lock:
        recipes = _load()
        if recipe_id not in recipes:
            return False
        del recipes[recipe_id]
        _save(recipes)
        return True
