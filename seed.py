"""Populate the starter food catalogue (safe to run more than once)."""
from src.app import create_app
from src.app.seed_data import seed_foods

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        added = seed_foods()
        print(f"Food catalogue ready ({added} new item(s) added).")
