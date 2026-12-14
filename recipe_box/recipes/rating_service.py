"""Business logic for recipe ratings."""

from sqlalchemy import func

from recipe_box.models import Rating, Recipe, User, db


def rate_recipe(username, recipe_id, payload):
    score = (payload or {}).get("score")
    if not isinstance(score, int) or isinstance(score, bool) or not 1 <= score <= 5:
        return False, "score must be an integer from 1 to 5"
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        return False, "recipe not found"
    user = User.query.filter_by(username=username).first()
    if user is None:
        return False, "owner not found"
    rating = Rating.query.filter_by(user_id=user.id, recipe_id=recipe.id).first()
    if rating is None:
        rating = Rating(user=user, recipe=recipe, score=score)
        db.session.add(rating)
    else:
        rating.score = score
    db.session.commit()
    return True, rating.to_dict()


def rating_summary(recipe_id):
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        return False, "recipe not found"
    count, average = (
        db.session.query(func.count(Rating.id), func.avg(Rating.score))
        .filter(Rating.recipe_id == recipe.id)
        .one()
    )
    ratings = (
        Rating.query.filter_by(recipe_id=recipe.id)
        .order_by(Rating.id.desc())
        .all()
    )
    return True, {
        "recipe_id": recipe.id,
        "count": count,
        "average": round(average, 2) if average is not None else None,
        "ratings": [rating.to_dict() for rating in ratings],
    }
