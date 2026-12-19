import os
from dotenv import load_dotenv

# Load local development settings when a .env file is present.
load_dotenv()


def _flag(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-only-change-me-before-deployment")
    # Flask-SQLAlchemy resolves relative SQLite URIs inside Flask's instance folder.
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///health_tracker.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    # Secure cookies need HTTPS. Default: on in production, but overridable with
    # SESSION_COOKIE_SECURE=false when running the production image over plain http://.
    SESSION_COOKIE_SECURE = _flag("SESSION_COOKIE_SECURE", os.getenv("FLASK_ENV") == "production")
    WTF_CSRF_ENABLED = True
    RESET_TOKEN_MINUTES = 30


class DevelopmentConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SESSION_COOKIE_SECURE = False
    SECRET_KEY = "test-only-key"


class ProductionConfig(Config):
    DEBUG = False
    SESSION_COOKIE_SECURE = _flag("SESSION_COOKIE_SECURE", True)


CONFIGS = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
