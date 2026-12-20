"""
Database Session & Transaction Management.
Supports PostgreSQL in production/Docker and zero-config SQLite locally.
"""
from __future__ import annotations

from typing import Generator, Optional
from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from config import settings


class Base(DeclarativeBase):
    pass


def build_engine(db_url: Optional[str] = None):
    url = db_url or settings.database_url
    is_sqlite = url.startswith("sqlite")
    connect_args = {"check_same_thread": False} if is_sqlite else {}
    eng = create_engine(
        url,
        connect_args=connect_args,
        pool_pre_ping=not is_sqlite,
        future=True,
    )
    if is_sqlite:
        @event.listens_for(eng, "connect")
        def _set_sqlite_pragma(dbapi_connection, _connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()
    return eng


engine = build_engine()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False, expire_on_commit=False)


_seeded_once = False


def get_db() -> Generator[Session, None, None]:
    global _seeded_once
    db = SessionLocal()
    try:
        if not _seeded_once:
            from database.seed import seed_database_if_empty
            seed_database_if_empty(db)
            _seeded_once = True
        yield db
    finally:
        db.close()
