import psycopg
from psycopg import errors
from psycopg.rows import TupleRow

from app.repository import CodeAlreadyExistsError, LinkRepository

SCHEMA = """
CREATE TABLE IF NOT EXISTS links (
    code TEXT PRIMARY KEY,
    url TEXT NOT NULL,
    clicks BIGINT NOT NULL DEFAULT 0
)
"""


def create_schema(connection: psycopg.Connection[TupleRow]) -> None:
    with connection.transaction():
        connection.execute(SCHEMA)


class PostgresLinkRepository(LinkRepository):
    # Each method runs in its own transaction: in Postgres a failed statement
    # aborts the whole transaction, so a duplicate code must not poison the
    # connection for the service's retry.
    def __init__(self, connection: psycopg.Connection[TupleRow]) -> None:
        self._connection = connection

    def add(self, code: str, url: str) -> None:
        try:
            with self._connection.transaction():
                self._connection.execute(
                    "INSERT INTO links (code, url) VALUES (%s, %s)", (code, url)
                )
        except errors.UniqueViolation as error:
            raise CodeAlreadyExistsError(code) from error

    def record_click(self, code: str) -> str | None:
        # Incrementing in SQL keeps concurrent clicks from overwriting each other.
        with self._connection.transaction():
            row = self._connection.execute(
                "UPDATE links SET clicks = clicks + 1 WHERE code = %s RETURNING url",
                (code,),
            ).fetchone()
        return None if row is None else str(row[0])

    def get_stats(self, code: str) -> tuple[str, int] | None:
        with self._connection.transaction():
            row = self._connection.execute(
                "SELECT url, clicks FROM links WHERE code = %s", (code,)
            ).fetchone()
        return None if row is None else (str(row[0]), int(row[1]))
