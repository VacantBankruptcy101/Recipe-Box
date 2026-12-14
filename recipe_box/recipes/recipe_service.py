"""Business logic for recipes: validation and ownership rules.

Each function returns ``(ok, result_or_error_message)``; routes translate
that into HTTP status codes.
"""

from recipe_box.models import Recipe, User, db

EDITABLE_FIELDS = ("title", "ingredients", "instructions", "servings", "prep_minutes")


def _validate(fields, partial=False):
    if not partial or "title" in fields:
        if not (fields.get("title") or "").strip():
            return "title is required"
    if "ingredients" in fields and not isinstance(fields["ingredients"], list):
        return "ingredients must be a list"
    for numeric in ("servings", "prep_minutes"):
        if numeric in fields and fields[numeric] is not None:
            if not isinstance(fields[numeric], (int, float)) or fields[numeric] < 0:
                return f"{numeric} must be a non-negative number"
    return None


def _clean(payload):
    return {k: payload[k] for k in EDITABLE_FIELDS if k in payload}


def list_recipes(owner=None):
    query = Recipe.query
    if owner is not None:
        query = query.join(Recipe.user).filter(User.username == owner)
    recipes = query.order_by(Recipe.id.desc()).all()
    return True, [recipe.to_dict() for recipe in recipes]


def get_recipe(recipe_id):
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        return False, "recipe not found"
    return True, recipe.to_dict()


def create_recipe(owner, payload):
    fields = _clean(payload or {})
    error = _validate(fields)
    if error:
        return False, error
    fields.setdefault("ingredients", [])
    fields.setdefault("instructions", "")
    user = User.query.filter_by(username=owner).first()
    if user is None:
        return False, "owner not found"
    recipe = Recipe(user=user, **fields)
    db.session.add(recipe)
    db.session.commit()
    return True, recipe.to_dict()


def update_recipe(owner, recipe_id, payload):
    ok, recipe = get_recipe(recipe_id)
    if not ok:
        return False, recipe
    if recipe["owner"] != owner:
        return False, "not your recipe"
    fields = _clean(payload or {})
    error = _validate(fields, partial=True)
    if error:
        return False, error
    recipe = db.session.get(Recipe, recipe_id)
    for key, value in fields.items():
        setattr(recipe, key, value)
    db.session.commit()
    return True, recipe.to_dict()


def delete_recipe(owner, recipe_id):
    ok, recipe = get_recipe(recipe_id)
    if not ok:
        return False, recipe
    if recipe["owner"] != owner:
        return False, "not your recipe"
    db.session.delete(db.session.get(Recipe, recipe_id))
    db.session.commit()
    return True, {"deleted": recipe_id}
