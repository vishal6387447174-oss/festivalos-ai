"""Vercel FastAPI ASGI Entrypoint for FESTIVALOS AI Backend."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for _p in (str(ROOT / "backend"), str(ROOT / "optimization-engine"), str(ROOT / "ai-engine"), str(ROOT)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from main import app  # noqa: E402, F401
