"""SQLite initialization and the additive Phase 5 upgrade."""
from src.app import db


def initialize():
    db.create_all()
    columns = [row[1] for row in db.session.execute(db.text("PRAGMA table_info(meal_items)"))]
    if "custom_food_name" not in columns:
        db.session.execute(db.text("ALTER TABLE meal_items ADD COLUMN custom_food_name VARCHAR(120)"))
    if "custom_calories_per_serving" not in columns:
        db.session.execute(db.text("ALTER TABLE meal_items ADD COLUMN custom_calories_per_serving FLOAT"))
    db.session.commit()
