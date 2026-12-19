# Bonus architecture and features

## Architecture
- App factory: create_app(config_name, test_config) selects DevelopmentConfig, TestingConfig or ProductionConfig and binds SQLAlchemy and CSRF per app. Named testing mode uses an isolated in-memory SQLite database. Existing dict-based test calls remain supported.
- Blueprints: the original seven domain blueprints remain; bonus_controller adds the new routes. Controllers translate HTTP input and delegate persistence to repositories.
- Repository: data.py provides explicit named query methods plus transaction operations; schema.py handles initialization and additive migrations. Controllers import models as entities, but contain no ORM queries or session calls. Benefits: queries and owner filters are reusable; trade-off: extra functions to maintain and routes still receive domain entities.
- Adapter: SMTPMailAdapter wraps smtplib behind send_reset(address, link); LocalMailAdapter uses the same interface for development without SMTP. Benefits: replaceable backend and testability; trade-off: configuration and error handling remain necessary.
- Strategy: MetricUnits and ImperialUnits implement weight_from_input and display_weight. The controller selects by user preference; all stored weights remain kilograms. Benefits: avoids duplicate conditional conversion in weight recording/charting; trade-off: two small classes.
- SQLite remains the single persistence engine. New tables are additive; existing rows are preserved. Back up the database volume before upgrading.

## Traceability
| ID | Feature | Route | Test |
|---|---|---|---|
| FR-21 | Search own meals by food name and category | GET /meals | test_search_meals |
| FR-22 | Edit a meal's date/category | GET/POST /meals/<id>/edit | test_edit_meal_details |
| FR-23 | Record, view and delete water intake by day | GET/POST /water; POST /water/<id>/delete | test_water_records |
| FR-24 | Favorite/unfavorite visible routines | GET /favorites; POST /routines/<id>/favorite | test_favorite_routines |
| FR-25 | Export personal records | GET /export | test_export_own_records |

## Data model changes
WaterRecord(record_id, user_id, record_date, amount_ml); user_id cascades on user deletion.
RoutineFavorite(user_id, routine_id) composite key; both foreign keys cascade on deletion. Favorites are filtered by current routine visibility on every read. Private records are never globally visible.
CSV export is private to the authenticated account and neutralizes formula-like user text.
