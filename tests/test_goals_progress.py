from datetime import date
from src.app import db
from src.app.models import User, Workout, WeightRecord, FitnessGoal, Meal, MealItem, FoodItem, WorkoutRoutine, RoutineShare
from tests.conftest import register, login

def test_goal_create_and_invalid_value(client):
    register(client); login(client)
    response = client.post("/goals", data={"goal_type":"weekly_workouts","target_value":"3"}, follow_redirects=True)
    assert b"Goal saved" in response.data
    bad = client.post("/goals", data={"goal_type":"weekly_workouts","target_value":"-1"}, follow_redirects=True)
    assert b"positive numeric target" in bad.data

def test_weight_rejects_nonpositive_and_accepts_positive(client):
    register(client); login(client)
    bad = client.post("/weight", data={"record_date":date.today().isoformat(),"weight_value":"0"}, follow_redirects=True)
    assert b"positive weight" in bad.data
    client.post("/weight", data={"record_date":date.today().isoformat(),"weight_value":"70"})
    assert WeightRecord.query.count() == 1

def test_progress_data_is_authenticated(client):
    assert client.get("/api/progress/weight").status_code == 302
    register(client); login(client)
    assert client.get("/api/progress/weight").status_code == 200
    assert client.get("/api/progress/weight?start=invalid").status_code == 400
