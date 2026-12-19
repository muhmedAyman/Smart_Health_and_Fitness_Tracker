from datetime import date
from src.app import db
from src.app.models import User, Workout, WeightRecord, FitnessGoal, Meal, MealItem, FoodItem, WorkoutRoutine, RoutineShare
from tests.conftest import register, login

def test_health_endpoint(client):
    assert client.get("/health").json["status"] == "ok"

def test_register_success(client):
    response = register(client)
    assert b"Account created" in response.data
    assert User.query.filter_by(email="test@example.com").first() is not None

def test_duplicate_email_rejected(client):
    register(client)
    response = register(client)
    assert b"already registered" in response.data
    assert User.query.filter_by(email="test@example.com").count() == 1

def test_login_valid_and_invalid(client):
    register(client)
    assert client.post("/login", data={"email":"test@example.com","password":"password123"}).status_code == 302
    client.get("/logout")
    response = client.post("/login", data={"email":"test@example.com","password":"wrongpass"})
    assert b"Invalid email or password" in response.data

def test_protected_route_redirects_after_logout(client):
    register(client); login(client)
    client.get("/logout")
    assert client.get("/dashboard").status_code == 302

def test_password_is_hashed(app):
    with app.app_context():
        user = User(name="Hash", email="hash@example.com")
        user.set_password("password123")
        assert user.password_hash != "password123"
        assert user.check_password("password123")

def test_profile_update(client):
    register(client); login(client)
    response = client.post("/profile", data={"name":"Updated","height_cm":"175","date_of_birth":"2000-01-01","preferred_units":"metric"}, follow_redirects=True)
    assert b"Profile updated" in response.data
    assert User.query.filter_by(email="test@example.com").first().name == "Updated"
