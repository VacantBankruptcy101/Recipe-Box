"""HTTP layer for recipes (JSON API).

Reads are public; creating, editing, and deleting require login, and only
the owner may modify a recipe (enforced in the service layer).
"""

from flask import Blueprint, jsonify, request, session

from recipe_box.auth.routes import login_required
from recipe_box.extensions import cache, limiter
from recipe_box.recipes import rating_service
from recipe_box.recipes import recipe_service

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.get("")
@recipes_bp.get("/")
@cache.cached(timeout=60, query_string=True)
def list_recipes():
    owner = request.args.get("owner")
    ok, result = recipe_service.list_recipes(owner=owner)
    return jsonify(result)


@recipes_bp.post("")
@recipes_bp.post("/")
@login_required
def create_recipe():
    ok, result = recipe_service.create_recipe(
        session["username"], request.get_json(silent=True)
    )
    if not ok:
        return jsonify(error=result), 400
    cache.clear()  # invalidate cached GET /recipes after successful write
    return jsonify(result), 201


@recipes_bp.get("/<recipe_id>")
def get_recipe(recipe_id):
    ok, result = recipe_service.get_recipe(recipe_id)
    if not ok:
        return jsonify(error=result), 404
    return jsonify(result)


@recipes_bp.put("/<recipe_id>")
@recipes_bp.patch("/<recipe_id>")
@login_required
def update_recipe(recipe_id):
    ok, result = recipe_service.update_recipe(
        session["username"], recipe_id, request.get_json(silent=True)
    )
    if not ok:
        status = 403 if result == "not your recipe" else 404 if result == "recipe not found" else 400
        return jsonify(error=result), status
    cache.clear()  # invalidate cached GET /recipes after successful write
    return jsonify(result)


@recipes_bp.delete("/<recipe_id>")
@login_required
def delete_recipe(recipe_id):
    ok, result = recipe_service.delete_recipe(session["username"], recipe_id)
    if not ok:
        status = 403 if result == "not your recipe" else 404
        return jsonify(error=result), status
    cache.clear()  # invalidate cached GET /recipes after successful write
    return jsonify(result)


@recipes_bp.post("/<recipe_id>/ratings")
@login_required
@limiter.limit("10 per minute")
def rate_recipe(recipe_id):
    ok, result = rating_service.rate_recipe(
        session["username"], recipe_id, request.get_json(silent=True)
    )
    if not ok:
        status = 404 if result == "recipe not found" else 400
        return jsonify(error=result), status
    cache.clear()  # invalidate cached rating summary + recipe list
    return jsonify(result), 201


@recipes_bp.get("/<recipe_id>/ratings")
@cache.cached(timeout=60)
def rating_summary(recipe_id):
    ok, result = rating_service.rating_summary(recipe_id)
    if not ok:
        return jsonify(error=result), 404
    return jsonify(result)
