# Smart Health & Fitness Tracker — Phase 5

A Flask MVC wellness tracker using SQLite. The same Phase 4 controller naming, templates and visual style are preserved.

## Team
- Mohamed Ayman — 202402335
- Yahia Ayman — 202401489
- Jomana Ashraf — 202400899
- Mariam Abdelfarrag — 202401248

## Documents
- [Final report](FinalReport.pdf)
- [Original Phase 2 SRS](docs/original_documents/SRS.pdf)
- [Original Phase 3 design](docs/original_documents/Design_Document.pdf)
- [Phase 4 report](docs/Phase4_Report.pdf)
- [SQLite design alignment](docs/Design_Alignment.md)
- [NFR verification](docs/NFR_Verification.md)
- [Deployment](deployment/README.md)

 It is a personal tracking tool, not a medical diagnostic system.

## Features mapped to SRS
- FR-01–03: registration, login, logout
- FR-04–05: profile management and one-time password recovery
- FR-06: fitness goals
- FR-07–11: workout CRUD, history filters, exercise entries
- FR-12–16: meal logging with custom food names, calories per serving and quantities, calorie calculations, daily summary and target comparison
- FR-17–18: weight records and authenticated progress data endpoints
- FR-19–20: workout routines, visibility, direct sharing and access control

## Run locally
1. Python 3.11+ recommended.
2. `python -m venv .venv`
3. Activate the environment.
4. `pip install -r requirements.txt`
5. Copy `.env.example` to `.env` and set a strong `SECRET_KEY`.
6. `python seed.py` to add a starter food catalogue (it is also added automatically on first start).
7. `python run.py` then open http://127.0.0.1:5000

## Demo account
Register your own account. The food catalogue is seeded separately; no shared demo password is embedded.

## Run tests
`pytest`

The suite contains 28 automated test functions, including a CSRF-enabled form test and two manual-food regression tests. The team ran the preceding 26-test baseline inside Docker: 26 passed in 20.46 seconds. See docs/evidence/05_Docker_Pytest_26_Passed.png and docs/NFR_Verification.md. It uses a temporary SQLite database and disables CSRF only in the test configuration.

## Docker
`docker compose up --build`
Then open http://localhost:5000. SQLite data persists in the `tracker_data` volume and the food catalogue is seeded automatically. Set `SESSION_COOKIE_SECURE=true` only when serving over HTTPS.

## Password recovery
Configure SMTP variables from `.env.example` to send reset links. Without SMTP, the token is written to the application log for local development only. Use SMTP in deployment.

## GitHub collaboration
Keep one integrated project in the repository. Team members can work on separate feature branches and coordinate shared files through pull requests. Avoid duplicate per-member copies of the application. The final ZIP must be generated from the fully merged `main` state.

## Important before production
- Replace the development secret key.
- Configure SMTP and HTTPS.
- Back up the SQLite volume.
- Execute the NFR verification checklist in `docs/NFR_Verification.md`; do not claim measured results until the team records them.

### Logging meals
Enter a food name, calories per serving and quantity (including decimal quantities). The form previews calories × quantity and the server calculates the saved total. The optional preset list fills the name and calories; both remain editable. Existing SQLite records are preserved by an additive schema update at startup. Back up the database before upgrading.
