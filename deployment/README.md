# Deployment

For local execution, install the Python dependencies and run python run.py from the project root.

For Docker, copy .env.example to .env, set SECRET_KEY, and run docker compose up --build.
Open http://localhost:5000 and http://localhost:5000/health.
The SQLite database persists in the tracker_data volume.
Configure SMTP if real password recovery email is needed. Keep secrets outside Git.
Use HTTPS for public hosting.

Before submission, run python -m pytest -v and confirm the GitHub Actions workflow succeeds on main.
