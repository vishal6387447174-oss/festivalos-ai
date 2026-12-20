"""
Database Session, Transaction Management & Optional Redis Cache Adapter.
Supports PostgreSQL in production/Docker and zero-config SQLite locally.
"""
from __future__ import annotations

from typing import Any, Dict, Generator, Optional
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


class EphemeralCacheAdapter:
    """Optional Redis cache with seamless in-memory fallback when Redis is unset."""
    def __init__(self, redis_url: str = ""):
        self._mem: Dict[str, Any] = {}
        self._redis = None
        if redis_url:
            try:
                import redis
                client = redis.Redis.from_url(redis_url, decode_responses=True, socket_connect_timeout=1.0)
                client.ping()
                self._redis = client
            except Exception:
                self._redis = None

    def set_value(self, key: str, value: str, ttl_sec: int = 120) -> None:
        if self._redis is not None:
            try:
                self._redis.setex(key, ttl_sec, value)
                return
            except Exception:
                pass
        self._mem[key] = value

    def get_value(self, key: str) -> Optional[str]:
        if self._redis is not None:
            try:
                return self._redis.get(key)
            except Exception:
                pass
        return self._mem.get(key)


cache_adapter = EphemeralCacheAdapter(settings.redis_url)