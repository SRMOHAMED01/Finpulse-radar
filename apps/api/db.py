"""PostgreSQL connection pool and relational query interface for FinPulse Radar."""

from __future__ import annotations

import logging
import os
from contextlib import contextmanager
from typing import Any, Generator

try:
    import psycopg2
    from psycopg2 import pool
    from psycopg2.extras import RealDictCursor
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False
    pool = None
    RealDictCursor = None

logger = logging.getLogger(__name__)

_POOL: pool.ThreadedConnectionPool | None = None


def get_db_config() -> dict[str, Any]:
    """Extract PostgreSQL connection parameters from environment variables."""
    return {
        "host": os.getenv("POSTGRES_HOST", "localhost"),
        "port": int(os.getenv("POSTGRES_PORT", "5432")),
        "dbname": os.getenv("POSTGRES_DB", "finpulse"),
        "user": os.getenv("POSTGRES_USER", "finpulse"),
        "password": os.getenv("POSTGRES_PASSWORD", "change_me"),
        "connect_timeout": int(os.getenv("POSTGRES_TIMEOUT", "5")),
    }


def get_pool(minconn: int = 1, maxconn: int = 10) -> pool.ThreadedConnectionPool:
    """Initialize or return the existing connection pool."""
    global _POOL
    if not PSYCOPG2_AVAILABLE:
        raise RuntimeError("psycopg2 is not installed. Install psycopg2-binary to enable PostgreSQL support.")
    if _POOL is None or _POOL.closed:
        config = get_db_config()
        _POOL = pool.ThreadedConnectionPool(minconn=minconn, maxconn=maxconn, **config)
        logger.info("Initialized PostgreSQL connection pool for %s@%s:%s/%s", config["user"], config["host"], config["port"], config["dbname"])
    return _POOL


@contextmanager
def get_connection() -> Generator[Any, None, None]:
    """Yield a managed database connection from the connection pool."""
    connection_pool = get_pool()
    conn = connection_pool.getconn()
    try:
        yield conn
    finally:
        connection_pool.putconn(conn)


def query(sql: str, params: tuple | list | dict = ()) -> list[dict[str, Any]]:
    """Execute a parameterized read query and return records as dictionaries."""
    with get_connection() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql, params)
            if cursor.description is not None:
                return cursor.fetchall()
            return []


def execute(sql: str, params: tuple | list | dict = ()) -> int:
    """Execute a parameterized DML/DDL statement and commit the transaction."""
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
            conn.commit()
            return cursor.rowcount


def init_db() -> None:
    """Create essential serving tables and indices if they do not exist."""
    schema_sql = """
    CREATE TABLE IF NOT EXISTS gold_correlations (
        event_id VARCHAR(64) NOT NULL,
        ticker VARCHAR(16) NOT NULL,
        published_at TIMESTAMPTZ NOT NULL,
        url TEXT,
        title TEXT NOT NULL,
        event_type VARCHAR(32),
        sentiment_label VARCHAR(16),
        sentiment_score NUMERIC(5, 4),
        ret_5m NUMERIC(10, 6),
        ret_1h NUMERIC(10, 6),
        ret_1d NUMERIC(10, 6),
        relevance_score NUMERIC(5, 4),
        score_components JSONB,
        warning TEXT DEFAULT 'Temporal association is not evidence of causation.',
        created_at TIMESTAMPTZ DEFAULT NOW(),
        PRIMARY KEY (event_id, ticker)
    );

    CREATE TABLE IF NOT EXISTS market_prices (
        ticker VARCHAR(16) NOT NULL,
        ts TIMESTAMPTZ NOT NULL,
        open NUMERIC(14, 4) NOT NULL,
        high NUMERIC(14, 4) NOT NULL,
        low NUMERIC(14, 4) NOT NULL,
        close NUMERIC(14, 4) NOT NULL,
        volume BIGINT NOT NULL,
        currency VARCHAR(8),
        source VARCHAR(32) NOT NULL,
        PRIMARY KEY (ticker, ts, source)
    );

    CREATE INDEX IF NOT EXISTS idx_gold_ticker ON gold_correlations (ticker);
    CREATE INDEX IF NOT EXISTS idx_gold_published ON gold_correlations (published_at DESC);
    CREATE INDEX IF NOT EXISTS idx_market_ticker_ts ON market_prices (ticker, ts DESC);
    """
    execute(schema_sql)
    logger.info("PostgreSQL database tables initialized.")
