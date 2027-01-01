import os
import sqlite3
from collections.abc import Iterator
from pathlib import Path

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.db import connect
from app.main import app
from app.postgres_repository import PostgresLinkRepository, create_schema
from app.repository import LinkRepository
from app.sqlite_repository import SqliteLinkRepository
from app.storage import get_repository


@pytest.fixture
def db(tmp_path: Path) -> Iterator[sqlite3.Connection]:
    connection = connect(tmp_path / "test.db")
    yield connection
    connection.close()


@pytest.fixture(params=["sqlite", "postgres"])
def repository(
    request: pytest.FixtureRequest, db: sqlite3.Connection
) -> Iterator[LinkRepository]:
    if request.param == "sqlite":
        yield SqliteLinkRepository(db)
        return

    # Postgres tests need a real server, e.g. the one from `docker compose up`.
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        # GitHub Actions sets CI=true. There, a missing URL is a broken setup,
        # and skipping would hide that Postgres is no longer tested.
        if os.environ.get("CI"):
            pytest.fail("TEST_DATABASE_URL must be set in CI")
        pytest.skip("TEST_DATABASE_URL is not set")
    with psycopg.connect(url) as connection:
        create_schema(connection)
        with connection.transaction():
            connection.execute("TRUNCATE links")
        yield PostgresLinkRepository(connection)


@pytest.fixture
def client(db: sqlite3.Connection) -> Iterator[TestClient]:
    app.dependency_overrides[get_repository] = lambda: SqliteLinkRepository(db)
    yield TestClient(app)
    app.dependency_overrides.clear()
