from datetime import date
from src.app import db
from src.app.models import User, Workout, WeightRecord, FitnessGoal, Meal, MealItem, FoodItem, WorkoutRoutine, RoutineShare
from tests.conftest import register, login

def test_meal_calorie_calculation(client):
    register(client); login(client)
    food = FoodItem.query.filter_by(name="Apple").first()
    client.post("/meals/new", data={"meal_date":date.today().isoformat(),"meal_type":"breakfast","food_id":str(food.food_id),"quantity":"2"})
    meal = Meal.query.first()
    assert meal.total_calories == 190
    rice = FoodItem.query.filter_by(name="Rice").first()
    client.post("/meals/new", data={"meal_date":date.today().isoformat(),"meal_type":"lunch",
        "food_id":[str(food.food_id),str(rice.food_id)],"quantity":["1","1"]})
    multi_meal = Meal.query.filter_by(meal_type="lunch").first()
    assert len(multi_meal.items) == 2 and multi_meal.total_calories == 225

def test_meal_item_edit_and_remove(client):
    register(client); login(client)
    food = FoodItem.query.filter_by(name="Apple").first()
    client.post("/meals/new", data={"meal_date":date.today().isoformat(),"meal_type":"snack","food_id":str(food.food_id),"quantity":"1"})
    item = MealItem.query.first()
    client.post(f"/meal-items/{item.meal_item_id}/update", data={"quantity":"3"})
    assert MealItem.query.first().calculated_calories == 285
    client.post(f"/meal-items/{item.meal_item_id}/delete")
    assert MealItem.query.count() == 0
    assert Meal.query.count() == 0

def test_daily_summary_and_goal_comparison(client):
    register(client); login(client)
    client.post("/goals", data={"goal_type":"daily_calories","target_value":"2000"})
    food = FoodItem.query.filter_by(name="Apple").first()
    client.post("/meals/new", data={"meal_date":date.today().isoformat(),"meal_type":"lunch","food_id":str(food.food_id),"quantity":"1"})
    response = client.get("/summary")
    assert b"95" in response.data and b"below target" in response.data
    assert b"Difference:" in response.data


def test_manual_meal_calculation_and_update(client):
    register(client); login(client)
    response = client.post("/meals/new", data={
        "meal_date": date.today().isoformat(), "meal_type": "lunch",
        "food_name": ["My food", "My food"],
        "calories_per_serving": ["120", "80"], "quantity": ["2.5", "1.5"]})
    assert response.status_code == 302
    meal = Meal.query.first()
    assert meal.total_calories == 420
    assert len(meal.items) == 2
    item = next(i for i in meal.items if i.unit_calories == 120)
    assert item.display_name == "My food"
    response = client.get(f"/meals/{meal.meal_id}/items")
    assert b"My food" in response.data
    client.post(f"/meal-items/{item.meal_item_id}/update", data={"quantity": "3"})
    assert meal.total_calories == 480
    client.post(f"/meals/{meal.meal_id}/items", data={
        "food_name": "Another food", "calories_per_serving": "50", "quantity": "2"})
    assert meal.total_calories == 580
    assert b"580" in client.get("/summary").data
    form = client.get("/meals/new").data
    assert b"__manual_food__" not in form and b"My food" not in form


def test_manual_meal_rejects_invalid_values(client):
    register(client); login(client)
    data = {"meal_date": date.today().isoformat(), "meal_type": "lunch",
            "food_name": "My food", "calories_per_serving": "100", "quantity": "2"}
    for changes in [{"food_name": "  "}, {"calories_per_serving": "-1"},
                    {"calories_per_serving": "nan"}, {"quantity": "0"},
                    {"quantity": "inf"}, {"food_name": ["A", "B"]}]:
        client.post("/meals/new", data={**data, **changes})
        assert Meal.query.count() == 0
        assert MealItem.query.count() == 0
    client.post("/meals/new", data={**data, "calories_per_serving": "0"})
    assert Meal.query.first().total_calories == 0
