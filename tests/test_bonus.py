"""HTTP integration tests for the five new requirements and factory modes."""
from datetime import date
import csv
import io
from src.app import create_app, db
from src.app.models import Meal, WaterRecord, WorkoutRoutine, RoutineFavorite, User
from tests.conftest import register, login

TODAY = date.today().isoformat()


def log_meal(client, name, category="lunch"):
    return client.post("/meals/new", data={"meal_date": TODAY, "meal_type": category,
        "food_name": name, "calories_per_serving": "100", "quantity": "2"})


def switch_user(client):
    client.get("/logout")
    register(client, name="Other", email="other@example.com")
    login(client, email="other@example.com")


def test_search_meals(client):
    register(client); login(client)
    log_meal(client, "Private soup")
    log_meal(client, "Bread", "breakfast")
    assert b"lunch" in client.get("/meals?search=soup").data
    assert b"No meals recorded" in client.get("/meals?search=soup&category=breakfast").data
    switch_user(client)
    assert b"No meals recorded" in client.get("/meals?search=soup").data


def test_edit_meal_details(client):
    register(client); login(client)
    log_meal(client, "Soup")
    meal = Meal.query.first()
    key = meal.meal_id
    assert client.get(f"/meals/{key}/edit").status_code == 200
    assert client.post(f"/meals/{key}/edit", data={"meal_date": "bad", "meal_type": "lunch"}).status_code == 200
    assert client.post(f"/meals/{key}/edit", data={"meal_date": "2026-01-02", "meal_type": "dinner"}).status_code == 302
    assert meal.meal_type == "dinner" and meal.total_calories == 200
    switch_user(client)
    assert client.get(f"/meals/{key}/edit").status_code == 404
    assert client.post(f"/meals/{key}/edit", data={"meal_date": TODAY, "meal_type": "snack"}).status_code == 404


def test_water_records(client):
    register(client); login(client)
    assert client.post("/water", data={"record_date": TODAY, "amount_ml": "-1"}).status_code == 200
    assert WaterRecord.query.count() == 0
    for amount in (250, 300):
        assert client.post("/water", data={"record_date": TODAY, "amount_ml": str(amount)}).status_code == 302
    assert b"550 ml" in client.get("/water").data
    assert client.get("/water?date=bad").status_code == 200
    key = WaterRecord.query.first().record_id
    switch_user(client)
    assert b"0 ml" in client.get("/water").data
    assert client.post(f"/water/{key}/delete").status_code == 404
    client.get("/logout"); login(client)
    assert client.post(f"/water/{key}/delete").status_code == 302
    assert WaterRecord.query.count() == 1


def test_favorite_routines(client):
    register(client); login(client)
    client.post("/routines", data={"title": "My private routine", "visibility": "private"})
    routine = WorkoutRoutine.query.first()
    key = routine.routine_id
    assert client.post(f"/routines/{key}/favorite").status_code == 302
    assert b"My private routine" in client.get("/favorites").data
    assert client.get(f"/routines/{key}").status_code == 200
    assert client.post(f"/routines/{key}/favorite").status_code == 302
    assert RoutineFavorite.query.count() == 0
    switch_user(client)
    assert client.post(f"/routines/{key}/favorite").status_code == 403
    assert client.post("/routines/99999/favorite").status_code == 404
    client.get("/logout"); login(client)
    client.post(f"/routines/{key}/visibility", data={"visibility": "public"})
    client.get("/logout"); login(client, email="other@example.com")
    assert client.post(f"/routines/{key}/favorite").status_code == 302
    assert b"My private routine" in client.get("/favorites").data
    client.get("/logout"); login(client)
    client.post(f"/routines/{key}/visibility", data={"visibility": "private"})
    client.get("/logout"); login(client, email="other@example.com")
    assert b"My private routine" not in client.get("/favorites").data


def test_export_own_records(client):
    assert client.get("/export").status_code == 302
    register(client); login(client)
    log_meal(client, "Soup")
    client.post("/water", data={"record_date": TODAY, "amount_ml": "300"})
    client.post("/workouts/new", data={"workout_date": TODAY, "workout_type": "=test", "duration_min": "10"})
    client.post("/weight", data={"record_date": TODAY, "weight_value": "70"})
    response = client.get("/export")
    assert response.status_code == 200 and response.mimetype == "text/csv"
    rows = list(csv.reader(io.StringIO(response.get_data(as_text=True))))
    assert {row[0] for row in rows[1:]} == {"meal", "workout", "weight", "water"}
    assert any(row[2] == "'=test" for row in rows)
    switch_user(client)
    assert len(list(csv.reader(io.StringIO(client.get("/export").get_data(as_text=True))))) == 1


def test_factory_isolation():
    first = create_app("testing")
    second = create_app("testing")
    assert first.config["TESTING"] and first.config["SQLALCHEMY_DATABASE_URI"] == "sqlite:///:memory:"
    with first.app_context():
        db.session.add(User(name="A", email="a@example.com", password_hash="test"))
        db.session.commit()
    with second.app_context():
        assert User.query.count() == 0
    try:
        create_app("invalid")
    except ValueError:
        pass
    else:
        assert False


def test_http_paths_and_units(client):
    register(client); login(client)
    for url in ("/dashboard", "/goals", "/profile", "/workouts", "/workouts/new",
                "/meals/new", "/summary", "/progress", "/routines", "/weight"):
        assert client.get(url).status_code == 200
    client.post("/profile", data={"name": "Test", "preferred_units": "imperial"})
    client.post("/weight", data={"record_date": TODAY, "weight_value": "154.3234"})
    response = client.get("/api/progress/weight").json
    assert response["unit"] == "lb" and response["data"][0]["value"] == 154.32
    assert client.get("/api/progress/workouts").status_code == 200
    assert client.get("/api/progress/calories").status_code == 200
    assert client.get("/api/progress/unknown").status_code == 404
    assert client.get("/api/progress/weight?start=bad").status_code == 400


def test_routine_exercises_and_validation(client):
    register(client); login(client)
    assert b"Enter a title" in client.post("/routines", data={"title": "", "visibility": "wrong"}).data
    client.post("/routines", data={"title": "Routine", "visibility": "private"})
    key = WorkoutRoutine.query.first().routine_id
    assert client.post(f"/routines/{key}", data={"exercise_name": "Squat", "sets": "3", "repetitions": "5"}).status_code == 302
    assert b"Squat" in client.get(f"/routines/{key}").data
    assert b"Enter valid exercise" in client.post(f"/routines/{key}", data={"exercise_name": ""}).data
    assert client.post(f"/routines/{key}/share", data={"email": "test@example.com"}).status_code == 302
    assert client.post(f"/routines/{key}/visibility", data={"visibility": "invalid"}).status_code == 302


def test_mail_adapter_and_strategies(monkeypatch):
    from src.app.services.mail import mail_adapter, SMTPMailAdapter, LocalMailAdapter
    from src.app.services.units import weight_strategy
    monkeypatch.delenv("SMTP_HOST", raising=False)
    assert isinstance(mail_adapter(), LocalMailAdapter)
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    assert isinstance(mail_adapter(), SMTPMailAdapter)
    assert weight_strategy("metric").display_weight(70) == 70
    assert weight_strategy("imperial").display_weight(70) == 154.32


def test_sqlite_upgrade(tmp_path):
    import sqlite3
    path = tmp_path / "old.db"
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE meal_items (meal_item_id INTEGER PRIMARY KEY, meal_id INTEGER, food_id INTEGER, quantity FLOAT, calculated_calories FLOAT)")
        connection.execute("INSERT INTO meal_items VALUES (1, 1, 1, 2, 100)")
    app = create_app("testing", {"SQLALCHEMY_DATABASE_URI": f"sqlite:///{path}"})
    with app.app_context():
        columns = [r[1] for r in db.session.execute(db.text("PRAGMA table_info(meal_items)"))]
        assert "custom_food_name" in columns and "custom_calories_per_serving" in columns
        assert db.session.execute(db.text("SELECT calculated_calories FROM meal_items")).scalar() == 100
