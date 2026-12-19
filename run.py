"""Development entry point for the Smart Health & Fitness Tracker."""
from pathlib import Path
import sys

# Ensure imports work when this file is launched directly from any working directory.
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.app import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
