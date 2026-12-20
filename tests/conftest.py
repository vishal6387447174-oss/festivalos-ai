"""
Shared Pytest Fixtures & Isolated Test Database Harness for FESTIVALOS AI.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent
for p in (
    str(ROOT_DIR),
    str(ROOT_DIR / "backend"),
    str(ROOT_DIR / "optimization-engine"),
    str(ROOT_DIR / "ai-engine"),
):
    if p not in sys.path:
        sys.path.insert(0, p)

# Use an isolated SQLite test database file so tests are repeatable and fast
TEST_DB_PATH = ROOT_DIR / "tests" / "test_festivalos.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH.as_posix()}"

import config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402
from database.session import SessionLocal  # noqa: E402
from database.seed import reset_festival_to_baseline  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def setup_clean_test_db():
    if TEST_DB_PATH.exists():
        try:
            TEST_DB_PATH.unlink()
        except OSError:
            pass
    db = SessionLocal()
    try:
        reset_festival_to_baseline(db, actor_username="pytest_harness", actor_role="admin")
    finally:
        db.close()
    yield
    if TEST_DB_PATH.exists():
        try:
            TEST_DB_PATH.unlink()
        except OSError:
            pass


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


def auth_headers(client: TestClient, role: str) -> dict:
    resp = client.post("/api/auth/quick-role", json={"role_name": role})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}