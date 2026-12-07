import logging
import os
import socket
import ssl
import sys
from collections.abc import AsyncGenerator
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

logger = logging.getLogger(__name__)

_LOCAL_PG_HOSTS = {"", "localhost", "127.0.0.1", "::1", "postgres", "db"}
_CLOUD_SSL_HOST_SUFFIXES = (
    ".neon.tech",
    ".supabase.co",
    ".supabase.com",
    ".aivencloud.com",
    ".render.com",
    ".railway.app",
    ".northflank.app",
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy 2.0 ORM models."""
    pass


def normalize_async_database_url(raw_url: str) -> tuple[str, dict[str, Any], bool]:
    """
    Normalize PostgreSQL URLs (including Neon / Supabase / Aiven / Northflank) for SQLAlchemy + asyncpg:
    - Converts `postgres://` and `postgresql://` -> `postgresql+asyncpg://`.
    - Strips libpq query parameters (`sslmode`, `channel_binding`) unsupported by asyncpg.
    - Enables SSL context and disables prepared-statement cache for PgBouncer poolers (e.g. Neon `-pooler`).
    Returns `(normalized_url, connect_args, is_remote_postgres)`.
    """
    url = raw_url.strip()
    if url.startswith("psql "):
        url = url[5:].strip()
    url = url.strip("'\"")
    if url.startswith("postgres://"):
        url = "postgresql+asyncpg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://") :]

    if not url.startswith("postgresql"):
        return url, {}, False

    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    is_remote = host not in _LOCAL_PG_HOSTS

    query_items = parse_qsl(parsed.query, keep_blank_values=True)
    cleaned_query: list[tuple[str, str]] = []
    ssl_mode = ""
    for key, val in query_items:
        lower_key = key.lower()
        if lower_key in ("sslmode", "ssl"):
            ssl_mode = val.lower()
            continue
        if lower_key == "channel_binding":
            continue
        cleaned_query.append((key, val))

    normalized = urlunparse(parsed._replace(query=urlencode(cleaned_query)))
    connect_args: dict[str, Any] = {}

    needs_ssl = (
        ssl_mode in ("require", "verify-ca", "verify-full", "prefer", "true", "1")
        or any(host.endswith(suffix) for suffix in _CLOUD_SSL_HOST_SUFFIXES)
    )
    if needs_ssl:
        connect_args["ssl"] = ssl.create_default_context()

    if is_remote or "-pooler" in host:
        # Avoid DuplicatePreparedStatementError on Neon / Supabase PgBouncer transaction poolers
        connect_args["statement_cache_size"] = 0
        connect_args["timeout"] = 20

    return normalized, connect_args, is_remote


def _can_connect_postgres(db_url: str) -> bool:
    if not db_url.startswith("postgresql"):
        return True
    try:
        parsed = urlparse(db_url)
        host = parsed.hostname or "localhost"
        port = parsed.port or 5432
        with socket.create_connection((host, port), timeout=1.0):
            return True
    except OSError:
        return False


def resolve_database_url() -> tuple[str, str, dict[str, Any]]:
    """Resolve active database URL (Portable SQLite, Cloud PostgreSQL e.g. Neon, or local dev fallback)."""
    if os.environ.get("LINGUAAI_PORTABLE") == "1" or getattr(sys, "frozen", False):
        return settings.LOCAL_SQLITE_URL, "sqlite_portable", {}

    normalized_url, pg_connect_args, is_remote_pg = normalize_async_database_url(
        settings.DATABASE_URL
    )
    if not normalized_url:
        logger.info(
            "DATABASE_URL is empty; using local async SQLite (%s).",
            settings.LOCAL_SQLITE_URL,
        )
        return settings.LOCAL_SQLITE_URL, "sqlite_default", {}
    if normalized_url.startswith("postgresql"):
        # Always trust configured remote cloud PostgreSQL (e.g. Neon) without falling back to ephemeral SQLite
        if is_remote_pg:
            logger.info("Using Cloud PostgreSQL database (%s).", urlparse(normalized_url).hostname)
            return normalized_url, "postgresql_cloud", pg_connect_args
        if _can_connect_postgres(normalized_url):
            return normalized_url, "postgresql", pg_connect_args
        if settings.AUTO_FALLBACK_SQLITE:
            logger.warning(
                "PostgreSQL at %s is unreachable; falling back to local async SQLite (%s) for seamless execution.",
                settings.DATABASE_URL,
                settings.LOCAL_SQLITE_URL,
            )
            return settings.LOCAL_SQLITE_URL, "sqlite_fallback", {}
    return normalized_url, "configured", pg_connect_args


ACTIVE_DATABASE_URL, ACTIVE_DB_MODE, ACTIVE_DB_CONNECT_ARGS = resolve_database_url()

engine_kwargs: dict[str, Any] = {"echo": False, "future": True}
if ACTIVE_DATABASE_URL.startswith("sqlite"):
    engine_kwargs["connect_args"] = {"check_same_thread": False}
else:
    engine_kwargs["pool_pre_ping"] = True
    engine_kwargs["pool_recycle"] = 240  # Recycle before Neon's 5-min idle suspend
    engine_kwargs["pool_size"] = 5
    engine_kwargs["max_overflow"] = 10
    if ACTIVE_DB_CONNECT_ARGS:
        engine_kwargs["connect_args"] = ACTIVE_DB_CONNECT_ARGS

engine: AsyncEngine = create_async_engine(ACTIVE_DATABASE_URL, **engine_kwargs)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency providing an async database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
