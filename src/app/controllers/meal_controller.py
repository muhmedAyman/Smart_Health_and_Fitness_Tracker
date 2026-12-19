from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.app.repositories import data as repo
from src.app.models import Meal, MealItem, FoodItem, FitnessGoal
from src.app.controllers.helpers import login_required, current_user, owned_or_404, finite_float, bounded_int, active_calorie_goal

meals = Blueprint("meals", __name__)
MEAL_TYPES = {"breakfast", "lunch", "dinner", "snack"}
MANUAL_FOOD = "__manual_food__"


def available_foods():
    return repo.foods(MANUAL_FOOD)


def read_items():
    quantities = request.form.getlist("quantity")
    names = request.form.getlist("food_name")
    calories = request.form.getlist("calories_per_serving")
    food_ids = request.form.getlist("food_id")
    items = []
    if not quantities:
        raise ValueError
    if names or calories:
        if len(names) != len(quantities) or len(calories) != len(quantities):
            raise ValueError
        # Manual values belong to each meal item, not to the shared food catalogue.
        food = repo.food_by_name(MANUAL_FOOD)
        if food is None:
            food = FoodItem(name=MANUAL_FOOD, calories_per_serving=0, serving_description="Manual entry")
            repo.add(food)
            repo.flush()
        for name, raw_calories, raw_quantity in zip(names, calories, quantities):
            name = name.strip()
            unit_calories = finite_float(raw_calories)
            quantity = finite_float(raw_quantity, 10_000)
            if not name or len(name) > 120 or unit_calories < 0 or quantity <= 0:
                raise ValueError
            items.append(MealItem(food_id=food.food_id, custom_food_name=name,
                                  custom_calories_per_serving=unit_calories, quantity=quantity,
                                  calculated_calories=round(unit_calories * quantity, 2)))
    else:
        # Preserve compatibility with the original catalogue-based meal form.
        if len(food_ids) != len(quantities):
            raise ValueError
        for food_id, raw_quantity in zip(food_ids, quantities):
            food = repo.get(FoodItem, bounded_int(food_id, 1, 2**63 - 1))
            quantity = finite_float(raw_quantity, 10_000)
            if not food or food.name == MANUAL_FOOD or quantity <= 0 or food.calories_per_serving is None or finite_float(food.calories_per_serving) < 0:
                raise ValueError
            items.append(MealItem(food_id=food.food_id, quantity=quantity,
                                  calculated_calories=round(quantity * food.calories_per_serving, 2)))
    return items

@meals.get("/meals")
@login_required
def meal_list():
    kind = request.args.get("category", "")
    search = request.args.get("search", "").strip()[:120]
    items = repo.meals_for(current_user().user_id, kind, search)
    return render_template("meals.html", meals=items, category=kind, search=search)

@meals.route("/meals/new", methods=["GET", "POST"])
@login_required
def create_meal():
    foods = available_foods()
    if request.method == "POST":
        try:
            meal_date = date.fromisoformat(request.form.get("meal_date", ""))
            meal_type = request.form.get("meal_type", "")
            if meal_type not in MEAL_TYPES:
                raise ValueError
            items = read_items()
            meal = Meal(user_id=current_user().user_id, meal_date=meal_date, meal_type=meal_type)
            meal.items.extend(items)
            repo.add(meal)
            repo.save()
            flash("Meal saved and calories calculated.", "success")
            return redirect(url_for("meals.meal_list"))
        except (ValueError, TypeError):
            repo.rollback()
            flash("Choose a valid date and category, enter a food name, non-negative calories and positive quantity.", "error")
    return render_template("meal_form.html", foods=foods, today=date.today().isoformat())

@meals.route("/meals/<int:meal_id>/items", methods=["GET", "POST"])
@login_required
def manage_items(meal_id):
    meal = owned_or_404(Meal, "meal_id", meal_id, current_user().user_id)
    foods = available_foods()
    if request.method == "POST":
        try:
            meal.items.extend(read_items())
            repo.save()
            return redirect(url_for("meals.manage_items", meal_id=meal_id))
        except (ValueError, TypeError):
            repo.rollback()
            flash("Enter a food name, non-negative calories and positive quantity.", "error")
    return render_template("meal_items.html", meal=meal, foods=foods)

@meals.post("/meal-items/<int:item_id>/update")
@login_required
def update_item(item_id):
    item = repo.meal_item_for(item_id, current_user().user_id)
    try:
        quantity = finite_float(request.form.get("quantity", "0"), 10_000)
        if quantity <= 0 or item.unit_calories is None or finite_float(item.unit_calories) < 0:
            raise ValueError
        item.quantity = quantity
        item.calculated_calories = round(quantity * item.unit_calories, 2)
        repo.save()
    except ValueError:
        flash("Quantity must be positive.", "error")
    return redirect(url_for("meals.manage_items", meal_id=item.meal_id))

@meals.post("/meal-items/<int:item_id>/delete")
@login_required
def delete_item(item_id):
    item = repo.meal_item_for(item_id, current_user().user_id)
    meal_id = item.meal_id
    if len(item.meal.items) == 1:
        repo.delete(item.meal)
        repo.save()
        flash("Empty meal removed.", "success")
        return redirect(url_for("meals.meal_list"))
    repo.delete(item)
    repo.save()
    return redirect(url_for("meals.manage_items", meal_id=meal_id))

@meals.get("/summary")
@login_required
def daily_summary():
    try:
        selected = date.fromisoformat(request.args.get("date", date.today().isoformat()))
    except ValueError:
        selected = date.today()
        flash("Invalid date; showing today.", "error")
    entries = repo.meals_on(current_user().user_id, selected)
    total = round(sum(m.total_calories for m in entries), 2)
    goal = active_calorie_goal(current_user().user_id, selected)
    target = goal.target_value if goal else None
    status = "comparison unavailable" if target is None else ("below target" if total < target else "at target" if total == target else "above target")
    return render_template("summary.html", selected=selected, meals=entries, total=total, target=target, status=status, difference=round(total-target, 2) if target is not None else None)
