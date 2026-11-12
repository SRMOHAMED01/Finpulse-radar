from unittest.mock import MagicMock, patch

from apps.api.db import get_db_config, query


def test_get_db_config_reads_env(monkeypatch):
    monkeypatch.setenv("POSTGRES_HOST", "db.example.test")
    monkeypatch.setenv("POSTGRES_PORT", "5433")
    monkeypatch.setenv("POSTGRES_DB", "testdb")
    monkeypatch.setenv("POSTGRES_USER", "tester")
    monkeypatch.setenv("POSTGRES_PASSWORD", "secret")

    config = get_db_config()
    assert config["host"] == "db.example.test"
    assert config["port"] == 5433
    assert config["dbname"] == "testdb"
    assert config["user"] == "tester"
    assert config["password"] == "secret"


def test_query_executes_parameterized_sql():
    mock_cursor = MagicMock()
    mock_cursor.description = [("col",)]
    mock_cursor.fetchall.return_value = [{"event_id": "e1", "score": 0.8}]
    mock_cursor.__enter__.return_value = mock_cursor

    mock_conn = MagicMock()
    mock_conn.cursor.return_value = mock_cursor
    mock_conn.__enter__.return_value = mock_conn

    with patch("apps.api.db.get_connection") as mock_get_conn:
        mock_get_conn.return_value.__enter__.return_value = mock_conn
        results = query("SELECT * FROM gold_correlations WHERE ticker = %s", ("AAPL",))

    assert len(results) == 1
    assert results[0]["event_id"] == "e1"
    mock_cursor.execute.assert_called_once_with(
        "SELECT * FROM gold_correlations WHERE ticker = %s", ("AAPL",)
    )
