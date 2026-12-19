import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import event
from sqlalchemy.engine import Engine
from config import CONFIGS

db = SQLAlchemy()
csrf = CSRFProtect()


@event.listens_for(Engine, "connect")
def _enable_sqlite_foreign_keys(dbapi_connection, connection_record):
    """SQLite ignores ON DELETE CASCADE unless foreign keys are switched on per connection."""
    import sqlite3
    if isinstance(dbapi_connection, sqlite3.Connection):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


def create_app(config_name=None, test_config=None):
    # Accept the original dictionary argument used by the Phase 5 tests.
    if isinstance(config_name, dict):
        test_config = config_name
        config_name = "testing" if test_config.get("TESTING") else None
    config_name = config_name or os.getenv("FLASK_ENV", "development")
    if config_name not in CONFIGS:
        raise ValueError("Unknown application configuration")
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(CONFIGS[config_name])
    app.config["APP_ENV"] = config_name
    if test_config:
        app.config.update(test_config)
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    csrf.init_app(app)

    from src.app import models  # noqa: F401
    from src.app.controllers.auth_controller import auth
    from src.app.controllers.profile_controller import profile
    from src.app.controllers.goal_controller import goals
    from src.app.controllers.workout_controller import workouts
    from src.app.controllers.meal_controller import meals
    from src.app.controllers.progress_controller import progress
    from src.app.controllers.routine_controller import routines

    for blueprint in (auth, profile, goals, workouts, meals, progress, routines):
        app.register_blueprint(blueprint)

    @app.get("/health")
    def health():
        return {"status": "ok"}

    def _error_page(code, title, message):
        def handler(error):
            return render_template("error.html", code=code, title=title, message=message), code
        return handler

    app.register_error_handler(400, _error_page(400, "Bad request", "The request could not be processed. If a form expired, go back, refresh the page and try again."))
    app.register_error_handler(403, _error_page(403, "Access denied", "You do not have permission to view this page."))
    app.register_error_handler(404, _error_page(404, "Page not found", "The page or record you asked for does not exist."))
    app.register_error_handler(500, _error_page(500, "Something went wrong", "An unexpected error occurred. Please try again."))

    with app.app_context():
        db.create_all()
        # Add the new optional fields to existing SQLite databases without deleting records.
        columns = [row[1] for row in db.session.execute(db.text("PRAGMA table_info(meal_items)"))]
        if "custom_food_name" not in columns:
            db.session.execute(db.text("ALTER TABLE meal_items ADD COLUMN custom_food_name VARCHAR(120)"))
        if "custom_calories_per_serving" not in columns:
            db.session.execute(db.text("ALTER TABLE meal_items ADD COLUMN custom_calories_per_serving FLOAT"))
        db.session.commit()
        # Make a fresh install (including Docker) usable straight away; tests manage their own data.
        if not app.config.get("TESTING"):
            from src.app.seed_data import seed_foods
            seed_foods()

    return app
