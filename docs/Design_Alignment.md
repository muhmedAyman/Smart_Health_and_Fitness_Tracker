# Phase 5 Design Alignment

The original Phase 3 document used MySQL. The Phase 4 report already records the switch to SQLite. Phase 5 therefore keeps SQLite; the schema is provided in schema.sql, with all 12 tables also defined in models.py.

MVC is unchanged from Phase 4:
- Model: models.py (SQLAlchemy)
- View: templates/ and static/style.css (same Phase 4 styling, with added pages)
- Controller: the existing *_controller.py names and two new domain controllers (meal and routine).
- Browser -> Flask Blueprint -> SQLAlchemy model -> SQLite -> Jinja view or progress API JSON.

Chart.js remains the chart library. The original workout/add URL is supported alongside workouts/new.

This note supersedes the original design's MySQL-specific technology details. The original SRS and Design PDFs are preserved.

The existing Phase 4 main commit observed on GitHub was 918139b5d5b65dbae973a88ca68038f777bb8223. All four team branches and their merged PRs were retained. No GitHub writes were made by this local package.
