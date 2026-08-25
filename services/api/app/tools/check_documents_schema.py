"""Safe local schema diagnostic for Business Documents.

This prints only booleans and the connection source variable name.
It intentionally never prints the database URL or any secret values.
"""

import asyncio

import asyncpg

from app.core.config import get_settings


async def main() -> None:
    settings = get_settings()
    print("databaseConnectionVariableName=SUPABASE_DB_URL")

    if settings.supabase_db_url is None:
        print("businessDocumentsTableExists=false")
        print("documentsSetupCompletedAtColumnExists=false")
        print("businessDocumentsSelectWorks=false")
        return

    connection = await asyncpg.connect(
        dsn=settings.supabase_db_url.get_secret_value(),
    )
    try:
        table_exists = await connection.fetchval(
            """
            select exists (
              select 1
              from information_schema.tables
              where table_schema = 'public'
                and table_name = 'business_documents'
            )
            """,
        )
        column_exists = await connection.fetchval(
            """
            select exists (
              select 1
              from information_schema.columns
              where table_schema = 'public'
                and table_name = 'business_workspaces'
                and column_name = 'documents_setup_completed_at'
            )
            """,
        )

        select_works = False
        if table_exists:
            try:
                await connection.fetch("select 1 from public.business_documents limit 1")
                select_works = True
            except Exception:
                select_works = False

        print(f"businessDocumentsTableExists={str(bool(table_exists)).lower()}")
        print(
            "documentsSetupCompletedAtColumnExists="
            f"{str(bool(column_exists)).lower()}",
        )
        print(f"businessDocumentsSelectWorks={str(bool(select_works)).lower()}")
    finally:
        await connection.close()


if __name__ == "__main__":
    asyncio.run(main())
