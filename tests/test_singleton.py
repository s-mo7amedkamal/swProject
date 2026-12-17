from unittest.mock import patch
from core.db_singleton import DatabaseConnection


def test_database_connection_singleton():
    db1 = DatabaseConnection()
    db2 = DatabaseConnection()
    assert db1 is db2


@patch("core.db_singleton.pyodbc.connect")
def test_database_connection_configure_and_connect(mock_connect):
    db = DatabaseConnection()
    original = db.connection_string
    try:
        db.configure("DRIVER={ODBC Driver 18 for SQL Server};DATABASE=KanbanTestDB;")
        assert "KanbanTestDB" in db.connection_string
        db.get_connection()
        mock_connect.assert_called_once()
    finally:
        db.connection_string = original
