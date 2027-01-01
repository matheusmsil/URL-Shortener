import os
from collections.abc import Iterator
from functools import cache

import psycopg
from psycopg.rows import TupleRow
from psycopg_pool import ConnectionPool

from app.db import connect as connect_sqlite
from app.postgres_repository import PostgresLinkRepository, create_schema
from app.repository import LinkRepository
from app.sqlite_repository import SqliteLinkRepository


@cache
def _postgres_pool(url: str) -> ConnectionPool[psycopg.Connection[TupleRow]]:
    # One pool per process, opened on first use: connecting to Postgres costs a
    # network round trip and authentication, too slow to repeat per request.
    pool: ConnectionPool[psycopg.Connection[TupleRow]] = ConnectionPool(
        url, min_size=1, max_size=10, open=True
    )
    with pool.connection() as connection:
        create_schema(connection)
    return pool


def get_repository() -> Iterator[LinkRepository]:
    """Pick the storage backend from configuration, one repository per request.

    DATABASE_URL set (postgresql://...): Postgres. Unset: SQLite at DATABASE_PATH.
    """
    database_url = os.environ.get("DATABASE_URL")
    if database_url:
        with _postgres_pool(database_url).connection() as connection:
            yield PostgresLinkRepository(connection)
        return

    sqlite_connection = connect_sqlite(os.environ.get("DATABASE_PATH", "links.db"))
    try:
        yield SqliteLinkRepository(sqlite_connection)
    finally:
        sqlite_connection.close()
