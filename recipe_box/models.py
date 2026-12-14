"""SQLAlchemy models."""

from datetime import datetime, timezone

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    recipes = db.relationship("Recipe", back_populates="user")
    ratings = db.relationship("Rating", back_populates="user")

    def to_dict(self):
        return {"id": self.id, "username": self.username}


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False, index=True
    )
    user = db.relationship("User", back_populates="recipes")
    ratings = db.relationship("Rating", back_populates="recipe")
    title = db.Column(db.String(200), nullable=False)
    ingredients = db.Column(db.JSON, nullable=False, default=list)
    instructions = db.Column(db.Text, nullable=False, default="")
    servings = db.Column(db.Float, nullable=True)
    prep_minutes = db.Column(db.Float, nullable=True)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.now(),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "owner": self.user.username if self.user else None,
            "title": self.title,
            "ingredients": self.ingredients or [],
            "instructions": self.instructions or "",
            "servings": self.servings,
            "prep_minutes": self.prep_minutes,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Rating(db.Model):
    __tablename__ = "ratings"
    __table_args__ = (
        db.UniqueConstraint("user_id", "recipe_id", name="uq_rating_user_recipe"),
        db.CheckConstraint("score >= 1 AND score <= 5", name="ck_rating_score_range"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    recipe_id = db.Column(
        db.Integer, db.ForeignKey("recipes.id"), nullable=False, index=True
    )
    score = db.Column(db.Integer, nullable=False)
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        server_default=db.func.now(),
    )

    user = db.relationship("User", back_populates="ratings")
    recipe = db.relationship("Recipe", back_populates="ratings")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "owner": self.user.username if self.user else None,
            "recipe_id": self.recipe_id,
            "score": self.score,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
