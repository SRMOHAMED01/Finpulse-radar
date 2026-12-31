"""PostgreSQL connection pool and relational query interface for FinPulse Radar."""

from __future__ import annotations

import importlib.util
import logging
import os
from collections.abc import Generator
from contextlib import contextmanager
from typing import Any

PSYCOPG2_AVAILABLE = importlib.util.find_spec("psycopg2") is not None
if PSYCOPG2_AVAILABLE:
    import psycopg2
    from psycopg2 import pool
    from psycopg2.extras import RealDictCursor
else:
    psycopg2 = None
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
    with get_connection() as conn, conn.cursor(cursor_factory=RealDictCursor) as cursor:
        cursor.execute(sql, params)
        if cursor.description is not None:
            return cursor.fetchall()
        return []


def execute(sql: str, params: tuple | list | dict = ()) -> int:
    """Execute a parameterized DML/DDL statement and commit the transaction."""
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.execute(sql, params)
        conn.commit()
        return cursor.rowcount


def executemany(sql: str, params_seq: list[tuple | list | dict]) -> int:
    """Execute a parameterized statement for many rows and commit once."""
    if not params_seq:
        return 0
    with get_connection() as conn, conn.cursor() as cursor:
        cursor.executemany(sql, params_seq)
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

    CREATE TABLE IF NOT EXISTS silver_news (
        event_id VARCHAR(64) PRIMARY KEY,
        source VARCHAR(64),
        url TEXT,
        title TEXT NOT NULL,
        body TEXT,
        published_at TIMESTAMPTZ NOT NULL,
        collected_at TIMESTAMPTZ,
        content_hash VARCHAR(64),
        language VARCHAR(16),
        entities JSONB,
        sentiment JSONB,
        classification JSONB,
        created_at TIMESTAMPTZ DEFAULT NOW()
    );

    CREATE INDEX IF NOT EXISTS idx_gold_ticker ON gold_correlations (ticker);
    CREATE INDEX IF NOT EXISTS idx_gold_published ON gold_correlations (published_at DESC);
    CREATE INDEX IF NOT EXISTS idx_market_ticker_ts ON market_prices (ticker, ts DESC);
    CREATE INDEX IF NOT EXISTS idx_silver_news_published ON silver_news (published_at DESC);
    """
    execute(schema_sql)
    logger.info("PostgreSQL database tables initialized.")


def upsert_gold_correlations(rows: list[dict[str, Any]]) -> int:
    """Insert or update Gold correlation rows in PostgreSQL."""
    if not rows:
        return 0
    import json as _json

    sql = """
    INSERT INTO gold_correlations (
        event_id, ticker, published_at, url, title, event_type,
        sentiment_label, sentiment_score, ret_5m, ret_1h, ret_1d,
        relevance_score, score_components, warning
    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT (event_id, ticker) DO UPDATE SET
        published_at = EXCLUDED.published_at,
        url = EXCLUDED.url,
        title = EXCLUDED.title,
        event_type = EXCLUDED.event_type,
        sentiment_label = EXCLUDED.sentiment_label,
        sentiment_score = EXCLUDED.sentiment_score,
        ret_5m = EXCLUDED.ret_5m,
        ret_1h = EXCLUDED.ret_1h,
        ret_1d = EXCLUDED.ret_1d,
        relevance_score = EXCLUDED.relevance_score,
        score_components = EXCLUDED.score_components,
        warning = EXCLUDED.warning
    """
    params = []
    for row in rows:
        sentiment = row.get("sentiment") or {}
        returns = row.get("returns") or {}
        params.append((
            row.get("event_id"), row.get("ticker"), row.get("published_at"), row.get("url"), row.get("title"),
            row.get("event_type"), sentiment.get("label"), sentiment.get("score"),
            returns.get("5m"), returns.get("1h"), returns.get("1d"),
            row.get("score"), _json.dumps(row.get("score_components") or {}),
            row.get("warning", "Temporal association is not evidence of causation."),
        ))
    return executemany(sql, params)


def upsert_market_prices(rows: list[dict[str, Any]]) -> int:
    """Insert or update market candle rows in PostgreSQL."""
    if not rows:
        return 0
    sql = """
    INSERT INTO market_prices (ticker, ts, open, high, low, close, volume, currency, source)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT (ticker, ts, source) DO UPDATE SET
        open = EXCLUDED.open,
        high = EXCLUDED.high,
        low = EXCLUDED.low,
        close = EXCLUDED.close,
        volume = EXCLUDED.volume,
        currency = EXCLUDED.currency
    """
    params = [(
        str(row.get("ticker", "")).upper(), row.get("ts"), row.get("open"), row.get("high"), row.get("low"),
        row.get("close"), row.get("volume"), row.get("currency"), row.get("source"),
    ) for row in rows]
    return executemany(sql, params)


def fetch_market_prices(
    ticker: str,
    start: str | None = None,
    end: str | None = None,
) -> list[dict[str, Any]]:
    """Read market candles from PostgreSQL, ordered by timestamp."""
    sql = """
    SELECT ticker, ts, open, high, low, close, volume, currency, source
    FROM market_prices
    WHERE ticker = %s
    """
    params: list[Any] = [ticker.upper()]
    if start:
        sql += " AND ts >= %s"
        params.append(start)
    if end:
        sql += " AND ts <= %s"
        params.append(end)
    sql += " ORDER BY ts ASC"
    rows = query(sql, tuple(params))
    normalized: list[dict[str, Any]] = []
    for row in rows:
        item = dict(row)
        ts = item.get("ts")
        if hasattr(ts, "isoformat"):
            iso = ts.isoformat()
            if iso.endswith("+00:00"):
                iso = iso[:-6] + "Z"
            item["ts"] = iso
        for field in ("open", "high", "low", "close"):
            if item.get(field) is not None:
                item[field] = float(item[field])
        if item.get("volume") is not None:
            item["volume"] = int(item["volume"])
        normalized.append(item)
    return normalized


def upsert_silver_news(rows: list[dict[str, Any]]) -> int:
    """Insert or update Silver news rows in PostgreSQL."""
    if not rows:
        return 0
    import json as _json

    sql = """
    INSERT INTO silver_news (
        event_id, source, url, title, body, published_at, collected_at,
        content_hash, language, entities, sentiment, classification
    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT (event_id) DO UPDATE SET
        source = EXCLUDED.source,
        url = EXCLUDED.url,
        title = EXCLUDED.title,
        body = EXCLUDED.body,
        published_at = EXCLUDED.published_at,
        collected_at = EXCLUDED.collected_at,
        content_hash = EXCLUDED.content_hash,
        language = EXCLUDED.language,
        entities = EXCLUDED.entities,
        sentiment = EXCLUDED.sentiment,
        classification = EXCLUDED.classification
    """
    params = []
    for row in rows:
        params.append((
            row.get("event_id"), row.get("source"), row.get("url"), row.get("title"), row.get("body"),
            row.get("published_at"), row.get("collected_at"), row.get("content_hash"), row.get("language"),
            _json.dumps(row.get("entities") or []),
            _json.dumps(row.get("sentiment") or {}),
            _json.dumps(row.get("classification") or {}),
        ))
    return executemany(sql, params)


def fetch_gold_correlations(event_id: str | None = None) -> list[dict[str, Any]]:
    """Read Gold correlation rows from PostgreSQL."""
    sql = """
    SELECT event_id, ticker, published_at, url, title, event_type,
           sentiment_label, sentiment_score, ret_5m, ret_1h, ret_1d,
           relevance_score, score_components, warning
    FROM gold_correlations
    """
    params: list[Any] = []
    if event_id:
        sql += " WHERE event_id = %s"
        params.append(event_id)
    sql += " ORDER BY published_at DESC, event_id, ticker"
    rows = query(sql, tuple(params))
    normalized = []
    for row in rows:
        item = dict(row)
        ts = item.get("published_at")
        if hasattr(ts, "isoformat"):
            iso = ts.isoformat()
            item["published_at"] = iso[:-6] + "Z" if iso.endswith("+00:00") else iso
        sentiment = {"label": item.pop("sentiment_label", None), "score": item.pop("sentiment_score", None)}
        if sentiment["score"] is not None:
            sentiment["score"] = float(sentiment["score"])
        returns = {"5m": item.pop("ret_5m", None), "1h": item.pop("ret_1h", None), "1d": item.pop("ret_1d", None)}
        for key, value in list(returns.items()):
            returns[key] = float(value) if value is not None else None
        components = item.get("score_components")
        if isinstance(components, str):
            try:
                import json as _json
                components = _json.loads(components)
            except (_json.JSONDecodeError, ValueError, TypeError):
                components = {}
        if item.get("relevance_score") is not None:
            item["score"] = float(item.pop("relevance_score"))
        item["sentiment"] = sentiment
        item["returns"] = returns
        item["score_components"] = components or {}
        normalized.append(item)
    return normalized


def fetch_silver_news(event_id: str | None = None) -> list[dict[str, Any]]:
    """Read Silver news rows from PostgreSQL."""
    sql = """
    SELECT event_id, source, url, title, body, published_at, collected_at,
           content_hash, language, entities, sentiment, classification
    FROM silver_news
    """
    params: list[Any] = []
    if event_id:
        sql += " WHERE event_id = %s"
        params.append(event_id)
    sql += " ORDER BY published_at DESC, event_id"
    rows = query(sql, tuple(params))
    normalized = []
    for row in rows:
        item = dict(row)
        for ts_field in ("published_at", "collected_at"):
            ts = item.get(ts_field)
            if hasattr(ts, "isoformat"):
                iso = ts.isoformat()
                item[ts_field] = iso[:-6] + "Z" if iso.endswith("+00:00") else iso
        for json_field in ("entities", "sentiment", "classification"):
            value = item.get(json_field)
            if isinstance(value, str):
                try:
                    import json as _json
                    value = _json.loads(value)
                except (_json.JSONDecodeError, ValueError, TypeError):
                    value = [] if json_field == "entities" else {}
            item[json_field] = value if value is not None else ([] if json_field == "entities" else {})
        normalized.append(item)
    return normalized


def fetch_serving_counts() -> dict[str, int]:
    """Return serving table counts from PostgreSQL."""
    counts = {"silver_news": 0, "silver_market": 0, "gold_correlations": 0}
    news = query("SELECT COUNT(*) AS n FROM silver_news")
    market = query("SELECT COUNT(*) AS n FROM market_prices")
    gold = query("SELECT COUNT(*) AS n FROM gold_correlations")
    if news:
        counts["silver_news"] = int(news[0].get("n", 0) or 0)
    if market:
        counts["silver_market"] = int(market[0].get("n", 0) or 0)
    if gold:
        counts["gold_correlations"] = int(gold[0].get("n", 0) or 0)
    return counts


def fetch_market_tickers() -> list[str]:
    return [row["ticker"] for row in query("SELECT DISTINCT ticker FROM market_prices ORDER BY ticker")]
