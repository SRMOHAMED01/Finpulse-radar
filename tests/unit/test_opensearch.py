from unittest.mock import MagicMock

from apps.api.opensearch import get_news_index, index_news_documents, to_news_document


def sample_article():
    return {
        "event_id": "evt1",
        "source": "test",
        "url": "https://example.com/a",
        "title": "Apple earnings beat",
        "body": "Profit rose.",
        "published_at": "2026-10-29T08:30:00Z",
        "collected_at": "2026-10-29T08:31:00Z",
        "language": "en",
        "entities": [{"ticker": "AAPL"}, {"ticker": "MSFT"}],
        "sentiment": {"label": "positive", "score": 0.7},
        "classification": {"event_type": "earnings"},
    }


def test_to_news_document_flattens_fields():
    doc = to_news_document(sample_article())
    assert doc["event_id"] == "evt1"
    assert doc["tickers"] == ["AAPL", "MSFT"]
    assert doc["sentiment_label"] == "positive"
    assert doc["event_type"] == "earnings"


def test_index_news_documents_indexes_by_event_id():
    client = MagicMock()
    client.indices.exists.return_value = True
    count = index_news_documents([sample_article()], client=client)
    assert count == 1
    client.index.assert_called_once()
    _args, kwargs = client.index.call_args
    assert kwargs["index"] == get_news_index()
    assert kwargs["id"] == "evt1"
    assert kwargs["body"]["title"] == "Apple earnings beat"
    client.indices.refresh.assert_called_once()
