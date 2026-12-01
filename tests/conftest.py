import pytest

import src.database.connection as db_connection

from src.database.schema import create_tables


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """
    Give each test its own temporary SQLite database.
    """
    monkeypatch.setattr(
        db_connection,
        "DATABASE_PATH",
        tmp_path / "test_database.db"
    )

    create_tables()