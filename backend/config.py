"""
Central Environment & Path Configuration for FESTIVALOS AI Backend.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = PROJECT_ROOT / "backend"
OPT_ENGINE_DIR = PROJECT_ROOT / "optimization-engine"
AI_ENGINE_DIR = PROJECT_ROOT / "ai-engine"
DIGITAL_TWIN_DIR = PROJECT_ROOT / "digital-twin-3d"

for p in (str(PROJECT_ROOT), str(BACKEND_DIR), str(OPT_ENGINE_DIR), str(AI_ENGINE_DIR)):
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
    app_name: str = "FESTIVALOS AI"
    app_version: str = "1.0.0"
    environment: str = os.getenv("ENVIRONMENT", "development")
    demo_mode: bool = os.getenv("DEMO_MODE", "true").lower() in ("1", "true", "yes")
    database_url: str = Field(default_factory=_default_database_url)
    redis_url: str = ""
    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "festivalos-dev-ephemeral-key-override-in-prod-9f8e7d6c5b4a")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 720
    llm_provider: str = "deterministic"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-4o-mini"
    email_provider: str = "log_only"
    sms_provider: str = "log_only"

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
