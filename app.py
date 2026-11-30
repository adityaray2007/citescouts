"""Entry point for Vercel. Locally, run engine.api:app from code/ instead (see README)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "code"))

from engine.api import app  # noqa: E402,F401
