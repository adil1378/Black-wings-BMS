"""Async PostgreSQL connection foundation.

This module owns the backend database pool. It does not run migrations and does
not connect until application code explicitly asks for a pool.
"""

from collections.abc import AsyncIterator

import asyncpg

from app.core.config import get_settings


_pool: asyncpg.Pool | None = None


class DatabaseNotConfiguredError(RuntimeError):
    """Raised when the backend database URL is not configured."""


async def get_database_pool() -> asyncpg.Pool:
    """Return the shared asyncpg pool, creating it lazily."""

    global _pool
    if _pool is not None:
        return _pool

    settings = get_settings()
    if settings.supabase_db_url is None:
        raise DatabaseNotConfiguredError("Backend database URL is not configured.")

    _pool = await asyncpg.create_pool(
        dsn=settings.supabase_db_url.get_secret_value(),
        min_size=1,
        max_size=5,
    )
    return _pool


async def close_database_pool() -> None:
    """Close the shared asyncpg pool if it was created."""

    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


async def acquire_connection() -> AsyncIterator[asyncpg.Connection]:
    """Acquire a database connection from the shared pool."""

    pool = await get_database_pool()
    async with pool.acquire() as connection:
        yield connection
