import re
from datetime import date
from src.app import create_app, db
from src.app.models import User, Workout, WeightRecord, PasswordResetToken, FoodItem
from tests.conftest import register, login


def _csrf_app(tmp_path):
    return create_app({"TESTING": True, "SECRET_KEY": "x",
                       "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'csrf.db'}"})


def test_forms_post_with_csrf_enabled(tmp_path):
    """Regression: templates must render a hidden csrf_token input, otherwise every form returns 400."""
    app = _csrf_app(tmp_path)
    client = app.test_client()

    def token(url):
        html = client.get(url).get_data(as_text=True)
        match = re.search(r'name="csrf_token"[^>]*value="([^"]+)"', html)
        assert match, f"no csrf_token input on {url}"
        return match.group(1)

    r = client.post("/register", data={"csrf_token": token("/register"), "name": "A",
                                       "email": "a@example.com", "password": "password123"})
    assert r.status_code == 302
    r = client.post("/login", data={"csrf_token": token("/login"), "email": "a@example.com",
                                    "password": "password123"})
    assert r.status_code == 302
    r = client.post("/weight", data={"csrf_token": token("/weight"), "record_date": date.today().isoformat(),
                                     "weight_value": "70"})
    assert r.status_code == 302
    assert client.post("/weight", data={"record_date": "2026-01-01", "weight_value": "70"}).status_code == 400


def test_non_finite_and_huge_numbers_rejected(client):
    register(client); login(client)
    for bad in ("nan", "inf", "1e999"):
        client.post("/weight", data={"record_date": date.today().isoformat(), "weight_value": bad})
    assert WeightRecord.query.count() == 0
    r = client.post("/workouts/new", data={"workout_date": date.today().isoformat(), "workout_type": "Run",
                                           "duration_min": "99999999999999999999"}, follow_redirects=True)
    assert r.status_code == 200 and Workout.query.count() == 0
    food = FoodItem.query.first()
    client.post("/meals/new", data={"meal_date": date.today().isoformat(), "meal_type": "lunch",
                                    "food_id": str(food.food_id), "quantity": "nan"})
    from src.app.models import Meal
    assert Meal.query.count() == 0


def test_stale_session_redirects_to_login(client, app):
    register(client); login(client)
    User.query.delete(); db.session.commit()
    assert client.get("/dashboard").status_code == 302


def test_invalid_email_rejected(client):
    r = register(client, email="not-an-email@")
    assert b"valid email" in r.data
    assert User.query.count() == 0


def test_password_reset_flow_and_token_invalidation(client, app):
    import hashlib
    register(client)
    client.post("/forgot-password", data={"email": "test@example.com"})
    client.post("/forgot-password", data={"email": "test@example.com"})
    assert PasswordResetToken.query.count() == 2
    # Build a known token and use it.
    from src.app.models import _utcnow
    from datetime import timedelta
    raw = "known-token-value"
    db.session.add(PasswordResetToken(user_id=User.query.first().user_id,
                                      token_hash=hashlib.sha256(raw.encode()).hexdigest(),
                                      expires_at=_utcnow() + timedelta(minutes=5)))
    db.session.commit()
    r = client.post(f"/reset-password/{raw}", data={"password": "newpassword99"}, follow_redirects=True)
    assert b"Password updated" in r.data
    assert PasswordResetToken.query.filter_by(used=False).count() == 0
    assert User.query.first().check_password("newpassword99")


def test_friendly_404_page(client):
    r = client.get("/does-not-exist")
    assert r.status_code == 404 and b"Page not found" in r.data


def test_foreign_keys_cascade_on_user_delete(client, app):
    register(client); login(client)
    client.post("/weight", data={"record_date": date.today().isoformat(), "weight_value": "70"})
    assert WeightRecord.query.count() == 1
    db.session.delete(User.query.first()); db.session.commit()
    assert WeightRecord.query.count() == 0
