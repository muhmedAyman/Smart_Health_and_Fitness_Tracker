from datetime import date
from src.app import db
from src.app.models import User, Workout, WeightRecord, FitnessGoal, Meal, MealItem, FoodItem, WorkoutRoutine, RoutineShare
from tests.conftest import register, login

def test_workout_create_and_edit(client):
    register(client); login(client)
    client.post("/workouts/new", data={"workout_date":date.today().isoformat(),"workout_type":"Running","duration_min":"30"})
    w = Workout.query.first()
    assert w and w.duration_min == 30
    client.post(f"/workouts/{w.workout_id}/edit", data={"workout_date":date.today().isoformat(),"workout_type":"Cycling","duration_min":"45"})
    assert Workout.query.first().workout_type == "Cycling"

def test_workout_delete_and_owner_check(client, app):
    register(client); login(client)
    with app.app_context():
        other = User(name="Other", email="other@example.com"); other.set_password("password123")
        db.session.add(other); db.session.flush()
        w = Workout(user_id=other.user_id, workout_date=date.today(), workout_type="Swim", duration_min=20)
        db.session.add(w); db.session.commit(); wid = w.workout_id
    assert client.get(f"/workouts/{wid}/edit").status_code == 404

def test_exercise_entry(client):
    register(client); login(client)
    client.post("/workouts/new", data={"workout_date":date.today().isoformat(),"workout_type":"Gym","duration_min":"50"})
    w = Workout.query.first()
    response = client.post(f"/workouts/{w.workout_id}/exercises", data={"exercise_name":"Squat","sets":"3","repetitions":"10"}, follow_redirects=True)
    assert b"Exercise added" in response.data
    assert len(w.exercises) == 1

def test_routine_sharing_and_access(client, app):
    register(client); login(client)
    with app.app_context():
        recipient = User(name="Recipient", email="recipient@example.com"); recipient.set_password("password123")
        db.session.add(recipient); db.session.commit()
    client.post("/routines", data={"title":"Starter plan","description":"Basic","visibility":"private"})
    routine = WorkoutRoutine.query.first()
    client.post(f"/routines/{routine.routine_id}/share", data={"email":"recipient@example.com"}, follow_redirects=True)
    assert RoutineShare.query.count() == 1
    assert routine.visibility == "shared"

def test_routine_private_access_denied(client, app):
    register(client); login(client)
    with app.app_context():
        owner = User(name="Owner", email="owner@example.com"); owner.set_password("password123")
        db.session.add(owner); db.session.flush()
        routine = WorkoutRoutine(owner_id=owner.user_id, title="Private", visibility="private")
        db.session.add(routine); db.session.commit(); rid = routine.routine_id
    assert client.get(f"/routines/{rid}").status_code == 403


def test_workout_delete_by_owner(client):
    from src.app.models import Workout
    register(client); login(client)
    client.post("/workouts/new", data={"workout_date":date.today().isoformat(),"workout_type":"Yoga","duration_min":"25"})
    workout = Workout.query.first()
    response = client.post(f"/workouts/{workout.workout_id}/delete", follow_redirects=True)
    assert b"Workout deleted" in response.data
    assert Workout.query.count() == 0
