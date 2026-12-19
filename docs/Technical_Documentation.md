# Technical Documentation

## Architecture
The application is a single Flask deployment with MVC separation. Controllers use the Phase 4 file naming convention (auth_controller.py, profile_controller.py, goal_controller.py, workout_controller.py, progress_controller.py, plus meal_controller.py and routine_controller.py). Controllers are Flask Blueprints, Models are SQLAlchemy entities and relationships, and Views are Jinja templates with a shared responsive layout. `create_app()` initializes extensions and registers domain blueprints.

## Database
SQLite is the persistence engine. SQLAlchemy creates tables from `src/app/models.py`. Main entities: users, password_reset_tokens, fitness_goals, workouts, exercise_entries, food_items, meals, meal_items, weight_records, workout_routines, routine_exercises, routine_shares. Foreign-key relationships and owner-scoped controller queries protect user records.

## Routes / API summary
- Auth: `/register`, `/login`, `/logout`, `/forgot-password`, `/reset-password/<token>`, `/dashboard`
- Profile/goals: `/profile`, `/goals`
- Workouts: `/workouts`, `/workouts/new`, `/workouts/<id>/edit`, `/workouts/<id>/delete`, `/workouts/<id>/exercises`
- Meals: `/meals`, `/meals/new`, `/meals/<id>/items`, `/summary`
- Progress: `/weight`, `/progress`, `/api/progress/weight`, `/api/progress/workouts`, `/api/progress/calories`
- Routines: `/routines`, `/routines/<id>`, `/routines/<id>/share`
- Health: `/health`

## Configuration and constraints
Use `.env.example` as a template. Set `SECRET_KEY` and SMTP variables for deployment. SQLite is selected as the agreed project database. The Phase 4 report already records the switch from MySQL. Chart.js is retained from the supplied Phase 5 app and loads over the internet. Password recovery uses SMTP when configured; without SMTP it logs the token for local development only. No wearable or third-party nutrition API is required by the SRS.

Manual foods are stored in optional meal_items.custom_food_name and custom_calories_per_serving fields, with a hidden shared placeholder food row preserving the existing non-null foreign key. Existing catalogue rows use their original values. The server computes item totals and uses the saved unit calories when a quantity changes. Startup adds the two optional SQLite columns if missing.
