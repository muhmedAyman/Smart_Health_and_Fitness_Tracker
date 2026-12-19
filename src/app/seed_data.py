"""Starter food catalogue shared by seed.py and application start-up."""
from src.app import db
from src.app.models import FoodItem

DEFAULT_FOODS = [
    ("Oatmeal", 150, "1 bowl"),
    ("Banana", 105, "1 medium banana"),
    ("Egg", 78, "1 large egg"),
    ("Chicken breast", 165, "100 g"),
    ("Rice, cooked", 130, "100 g"),
    ("Greek yogurt", 100, "170 g"),
    ("Apple", 95, "1 medium apple"),
    ("Whole wheat bread", 80, "1 slice"),
]


def seed_foods():
    """Insert any missing default foods. Safe to run repeatedly."""
    added = 0
    for name, calories, serving in DEFAULT_FOODS:
        if not FoodItem.query.filter_by(name=name).first():
            db.session.add(FoodItem(name=name, calories_per_serving=calories, serving_description=serving))
            added += 1
    db.session.commit()
    return added
