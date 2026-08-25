import asyncio

import pytest

from app.core import database
from app.core.database import DatabaseNotConfiguredError


def test_database_helpers_import():
    assert callable(database.get_database_pool)
    assert callable(database.close_database_pool)
    assert callable(database.acquire_connection)


def test_get_database_pool_without_url_fails_safely(monkeypatch):
    class SettingsWithoutDatabaseUrl:
        supabase_db_url = None

    monkeypatch.setattr(database, "_pool", None)
    monkeypatch.setattr(database, "get_settings", lambda: SettingsWithoutDatabaseUrl())

    with pytest.raises(DatabaseNotConfiguredError) as exc:
        asyncio.run(database.get_database_pool())

    assert "database URL" in str(exc.value)


def test_close_database_pool_without_pool_is_safe(monkeypatch):
    monkeypatch.setattr(database, "_pool", None)

    asyncio.run(database.close_database_pool())

    assert database._pool is None
