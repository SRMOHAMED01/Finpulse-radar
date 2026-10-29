import pytest
from ingestion.common.ids import make_event_id, make_content_hash, utc_now_iso


def test_event_id_stable():
    a = make_event_id("https://example.com/article?utm_source=x")
    b = make_event_id("https://example.com/article")
    assert a == b


def test_content_hash_changes():
    h1 = make_content_hash("title", "body")
    h2 = make_content_hash("title", "body2")
    assert h1 != h2


def test_utc_now_iso():
    assert utc_now_iso().endswith("Z")
