"""Optional sample data for local demonstration. Run: python seed.py"""
from datetime import date
from src.app import create_app, db
from src.app.models import User, FitnessGoal, Workout, WeightRecord

app = create_app()
with app.app_context():
    demo = User.query.filter_by(email="demo@example.com").first()
    if not demo:
        demo = User(name="Demo User", email="demo@example.com")
        demo.set_password("demo123")
        db.session.add(demo)
        db.session.flush()
        db.session.add(FitnessGoal(user_id=demo.user_id, goal_type="weekly_workouts", target_value=3))
        db.session.add(Workout(user_id=demo.user_id, workout_date=date.today(), workout_type="Walking", duration_min=30, notes="Sample workout"))
        db.session.add(WeightRecord(user_id=demo.user_id, record_date=date.today(), weight_value=70.0))
        db.session.commit()
        print("Sample account created: demo@example.com / demo123")
    else:
        print("Sample account already exists.")
