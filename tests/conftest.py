import pytest
from src.app import create_app, db
from src.app.models import User, FoodItem

@pytest.fixture()
def app(tmp_path):
    app = create_app({
        "TESTING": True,
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "test-secret",
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}",
    })
    app_context = app.app_context()
    app_context.push()
    db.drop_all()
    db.create_all()
    db.session.add_all([
        FoodItem(name="Apple", calories_per_serving=95, serving_description="1 apple"),
        FoodItem(name="Rice", calories_per_serving=130, serving_description="100 g"),
    ])
    db.session.commit()
    yield app
    db.session.remove()
    db.drop_all()
    app_context.pop()

@pytest.fixture()
def client(app):
    return app.test_client()

def register(client, name="Test User", email="test@example.com", password="password123"):
    return client.post("/register", data={"name":name,"email":email,"password":password}, follow_redirects=True)

def login(client, email="test@example.com", password="password123"):
    return client.post("/login", data={"email":email,"password":password}, follow_redirects=True)
