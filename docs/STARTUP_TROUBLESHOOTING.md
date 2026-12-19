# Startup troubleshooting

Run commands from the extracted project root (the folder containing `run.py` and `requirements.txt`).

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python seed.py
python run.py
```

If Python reports `No module named src`, confirm the terminal's current directory is the project root and that the `src/__init__.py` and `src/app/__init__.py` files exist. The entry point also adds its own project root to `sys.path` to make direct execution more robust.

If startup reports `No module named flask` or another dependency, install the requirements in the same Python environment used to run `python run.py`.

The default database is SQLite. The local database is created under Flask's `instance` directory; Docker Compose uses a persistent named volume.

## Windows PowerShell activation policy

If `.venv\Scripts\Activate.ps1` is blocked by the PowerShell execution policy, you do not need to change the machine-wide policy. Either activate through Command Prompt:

```bat
.venv\Scripts\activate.bat
```

or keep using PowerShell and call the virtual-environment executables directly:

```powershell
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m pytest
.venv\Scripts\python.exe seed.py
.venv\Scripts\python.exe run.py
```

## SQLAlchemy foreign-key table names

All ORM models now declare explicit plural `__tablename__` values. This keeps the model table names aligned with the foreign-key targets such as `workouts.workout_id`, `meals.meal_id`, `food_items.food_id`, and `workout_routines.routine_id`.

## Docker

`docker compose up --build` seeds the starter food catalogue automatically on first start. The site is served over plain HTTP on http://localhost:5000, so `SESSION_COOKIE_SECURE` defaults to `false` in `docker-compose.yml`; set it to `true` only when the app is behind HTTPS.

## Forms return "Bad request"

Forms need the hidden `csrf_token` field. If you add a new form to a template, include `<input type="hidden" name="csrf_token" value="{{ csrf_token() }}">` inside it.
