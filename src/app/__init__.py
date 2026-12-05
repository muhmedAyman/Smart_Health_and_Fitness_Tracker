import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from config import Config

# Database connection used by the Model layer.
db = SQLAlchemy()


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)

    from src.app import models  # noqa: F401
    from src.app.controllers.auth_controller import auth
    from src.app.controllers.profile_controller import profile
    from src.app.controllers.goal_controller import goals
    from src.app.controllers.workout_controller import workouts
    from src.app.controllers.progress_controller import progress

    app.register_blueprint(auth)
    app.register_blueprint(profile)
    app.register_blueprint(goals)
    app.register_blueprint(workouts)
    app.register_blueprint(progress)

    with app.app_context():
        db.create_all()

    return app
