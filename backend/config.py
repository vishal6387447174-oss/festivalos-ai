"""
Central Environment & Path Configuration for FESTIVALOS Planner Backend.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
OPT_ENGINE_DIR = PROJECT_ROOT / "optimization-engine"

for p in (str(PROJECT_ROOT), str(BACKEND_DIR), str(OPT_ENGINE_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)


def _default_database_url() -> str:
    env_url = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL") or os.getenv("POSTGRES_PRISMA_URL") or ""
    if env_url:
        if env_url.startswith("postgres://"):
            return env_url.replace("postgres://", "postgresql+psycopg2://", 1)
        return env_url
    if os.getenv("VERCEL"):
        return "sqlite:////tmp/festivalos.db"
    return f"sqlite:///{(PROJECT_ROOT / 'festivalos.db').as_posix()}"


class Settings(BaseSettings):
    app_name: str = "FESTIVALOS"
    app_version: str = "1.0.0"
    environment: str = os.getenv("ENVIRONMENT", "development")
    database_url: str = Field(default_factory=_default_database_url)


settings = Settings()
